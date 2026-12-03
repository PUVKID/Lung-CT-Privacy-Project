"""Actual saved inputs and selected-model feature evidence, with Korean captions."""
from pathlib import Path
import html
import json
import math
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import torch
from .identity import file_sha256, safe_path, json_digest
from .state import atomic_json, check_stop_requested, now_kst
from .reconstruction import preserve_classifier, artifact, verify_artifact

LEVELS = ("conv1", "bn1_relu", "maxpool", "layer1", "layer2", "layer3", "layer4")
CAPTIONS = {
    "00_original_512": "블러 0 공통 기준 사진. 원본에서 복사한 영상이며, 이 대표 표본에는 증강을 하지 않았습니다. 모든 강도는 이 사진과 동일한 표본을 비교합니다.",
    "01_actual_blurred_512": "이 강도에서 실제로 저장하고 학습에 사용한 입력 사진입니다. 이 PNG를 읽고 정규화한 뒤 Conv1에 넣으며, 학습 중 다시 블러하지 않습니다.",
    "02_conv1_all64": "Conv1의 실제 FP32 출력 64채널입니다. 분할 학습에서는 이 피처맵을 후단으로 전달합니다. 채널별 대비를 자동 조절한 보기용 그림입니다.",
    "03_conv1_fixed_scale": "같은 모델로 블러 0 대표 사진을 통과시켜 얻은 채널별 표시 범위를 사용합니다. 입력 블러가 특징에 미친 영향을 대비 자동 조절의 영향을 줄여 비교합니다.",
    "04_bn1_relu": "Conv1 뒤의 배치 정규화와 ReLU 결과입니다. 음수 반응을 제거한 특징이며, 이번 실험의 전송 경계는 이 단계 앞인 Conv1입니다.",
    "05_maxpool": "최대 풀링 결과입니다. 공간 크기를 줄이면서 강한 반응을 남깁니다. 그림은 전체 채널 중 최대 64개를 보여줍니다.",
    "06_layer1": "ResNet 첫 번째 잔차 블록 묶음의 출력입니다. Conv1과 별개의 단계이며 이번 실험에서는 후단에서 처리합니다.",
    "07_layer2": "ResNet 두 번째 잔차 블록 묶음의 출력입니다. 더 넓은 영역의 특징을 조합합니다.",
    "08_layer3": "ResNet 세 번째 잔차 블록 묶음의 출력입니다. 깊은 단계의 특징 반응을 보여줍니다.",
    "09_layer4": "ResNet 마지막 잔차 블록 묶음의 출력입니다. 이후 전역 평균·공간 표준편차를 이용한 분류기를 거쳐 OK 또는 NG를 예측합니다.",
}

def _array(tensor):
    result = tensor.detach().float().cpu().numpy().copy()
    if not np.isfinite(result).all():
        raise ValueError('시각화에 NaN/Inf 수치가 있습니다.')
    return result

def _feature_grid(tensor, destination, *, label, reference=None):
    value = _array(tensor)
    if value.ndim != 3:
        raise ValueError('특징맵은 C×H×W 텐서여야 합니다.')
    channels, height, width = value.shape
    indexes = np.linspace(0, channels-1, num=min(64, channels), dtype=int)
    reference_value = None if reference is None else _array(reference)
    if reference_value is not None and reference_value.shape != value.shape:
        raise ValueError('공통 표시 범위의 원본 특징맵 크기가 다릅니다.')
    # Conv1은 256×256 채널을 줄이지 않고 8×8 격자로 모두 표시합니다.
    columns, rows, padding, caption, header = 8, math.ceil(len(indexes)/8), 4, 18, 38
    cell_width, cell_height = width+padding, height+padding+caption
    canvas = Image.new('RGB', (columns*cell_width, rows*cell_height+header), (13, 19, 29))
    draw = ImageDraw.Draw(canvas)
    scale_name = 'fixed per-channel range from unblurred Conv1' if reference is not None else 'per-channel auto contrast (display only)'
    draw.text((8, 4), f'{label} | {len(indexes)}/{channels} channels | native {width}x{height} pixels', fill=(225,235,240))
    draw.text((8, 20), scale_name, fill=(255,210,135))
    records = []
    for index, channel in enumerate(indexes):
        plane = value[channel]
        minimum, maximum = float(plane.min()), float(plane.max())
        scale = plane if reference_value is None else reference_value[channel]
        lo, hi = float(scale.min()), float(scale.max())
        if hi > lo:
            shown = np.rint(255 * (plane-lo)/(hi-lo)).clip(0, 255).astype(np.uint8)
        else:
            shown = np.full(plane.shape, 128, dtype=np.uint8)
        column, row = index % columns, index // columns
        left, top = column*cell_width, header+row*cell_height
        draw.text((left+2, top+2), f'CH {int(channel):02d}', fill=(220,230,235))
        canvas.paste(Image.fromarray(shown).convert('RGB'), (left+2, top+caption))
        records.append({'channel': int(channel), 'min': minimum, 'max': maximum,
                        'mean': float(plane.mean(dtype=np.float64)), 'std': float(plane.std(dtype=np.float64)),
                        'display_min': lo, 'display_max': hi,
                        'display_clipped_fraction': float(np.mean((plane < lo) | (plane > hi)))})
    canvas.save(destination)
    return {'shape': list(value.shape), 'overall_min': float(value.min()), 'overall_max': float(value.max()),
            'overall_mean': float(value.mean(dtype=np.float64)), 'overall_std': float(value.std(dtype=np.float64)),
            'channels_displayed': records, 'native_channel_resolution_preserved': True,
            'all_channels_displayed': len(indexes) == channels,
            'display_normalization': 'unblurred_conv1_minmax_each_channel' if reference is not None else 'minmax_each_channel_for_visualization_only'}


def font_path():
    local = Path(os.environ.get('LOCALAPPDATA', str(Path.home() / 'AppData/Local')))
    candidates = [local / 'Microsoft/Windows/Fonts/NanumGothic.ttf',
                  local / 'Microsoft/Windows/Fonts/NanumGothic.ttf',
                  Path('C:/Windows/Fonts/malgun.ttf'),
                  Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')]
    return next((path for path in candidates if path.is_file()), None)


def captioned_image(source, destination, title, caption):
    """Keep the unaltered image separately; this presentation PNG has a caption."""
    with Image.open(source) as image:
        original = image.convert('RGB')
    width = max(640, original.width)
    selected = font_path()
    body_size = max(18, min(32, width // 30))
    font = ImageFont.truetype(str(selected), body_size) if selected else ImageFont.load_default(size=body_size)
    heading = ImageFont.truetype(str(selected), body_size+4) if selected else font
    scratch = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    def wrap(text, selected_font):
        lines, line = [], ''
        for char in text:
            if char == '\n' or scratch.textlength(line+char, font=selected_font) > width-48:
                lines.append(line)
                line = '' if char == '\n' else char
            else:
                line += char
        if line:
            lines.append(line)
        return lines
    lines = wrap(caption, font)
    heading_lines = wrap(title, heading)
    heading_height = len(heading_lines)*(body_size+14)
    body_top = 42 + heading_height
    foot_height = body_top + len(lines)*(body_size+10) + 20
    result = Image.new('RGB', (width, original.height+foot_height), 'white')
    result.paste(original, ((width-original.width)//2, 0))
    draw = ImageDraw.Draw(result)
    draw.line((24, original.height+14, width-24, original.height+14), fill='#16a6a6', width=3)
    for index, text in enumerate(heading_lines):
        draw.text((24, original.height+26+index*(body_size+14)), text, font=heading, fill='#162c42')
    for index, text in enumerate(lines):
        draw.text((24, original.height+body_top+index*(body_size+10)), text, font=font, fill='#222222')
    result.save(destination)
    return {'font_file': str(selected) if selected else None, 'body_pixel_size': body_size,
            'caption': caption, 'unmodified_input_separate': True}


def _representatives(train_records):
    result = {}
    for row in sorted(train_records, key=lambda item: item['id']):
        if row.get('canonical'):
            result.setdefault('NG' if row['label'] else 'OK', row)
    if set(result) != {'OK', 'NG'}:
        raise ValueError('대표 사진용 학습 분할에 OK와 NG 원본 표본이 모두 필요합니다.')
    return result


def _load_gray(row, key, hash_key, root, device):
    path = safe_path(root, row[key])
    if file_sha256(path) != row[hash_key]:
        raise ValueError('대표 사진의 실제 입력 파일이 기록과 다릅니다.')
    with Image.open(path) as image:
        value = np.asarray(image, dtype=np.uint8).copy()
        if image.mode != 'L':
            raise ValueError('대표 입력은 저장된 8비트 흑백 PNG여야 합니다.')
    return torch.from_numpy(value).to(device).float().div_(255)[None, None].expand(-1, 3, -1, -1)


def _capture(model, images, detailed):
    seen, counts = {}, {'blur': 0, 'conv1': 0}
    def blur_hook(*_):
        counts['blur'] += 1
    def conv_pre(_module, inputs):
        counts['conv1'] += 1
        seen['normalized'] = inputs[0].detach().clone()
    hooks = [model.blur.register_forward_hook(blur_hook), model.edge.register_forward_pre_hook(conv_pre)]
    try:
        features = model.transmitted_features_from_blurred(images)
    finally:
        for hook in hooks:
            hook.remove()
    if counts != {'blur': 0, 'conv1': 1}:
        raise ValueError('저장된 입력 PNG→정규화→Conv1 경로가 다릅니다. 이중 블러를 중단합니다.')
    if not torch.equal(seen['normalized'], (images.float()-model.rgb_mean)/model.rgb_std):
        raise ValueError('Conv1에 실제 저장 사진과 다른 값이 들어갔습니다.')
    if features.dtype != torch.float32:
        raise ValueError('전송 피처맵이 FP32가 아닙니다.')
    outputs = {'conv1': features.detach().cpu().clone()}
    if detailed:
        current = model.stage_module('relu')(model.stage_module('bn1')(features))
        outputs['bn1_relu'] = current.detach().cpu().clone()
        current = model.stage_module('maxpool')(current)
        outputs['maxpool'] = current.detach().cpu().clone()
        for name in ('layer1', 'layer2', 'layer3', 'layer4'):
            current = model.stage_module(name)(current)
            outputs[name] = current.detach().cpu().clone()
    return outputs, {'model_blur_calls': 0, 'conv1_calls': 1, 'conv1_input_equals_saved_png_normalized': True,
                     'transmitted_dtype': str(features.dtype), 'transmitted_shape': list(features.shape),
                     'source': 'saved_sigma_png8', 'blur_applied_offline_once': True}


def _write_gallery(folder, entries, headline):
    figures = ''.join('<figure><a href="'+html.escape(entry['file'])+'"><img loading="lazy" src="'+
                      html.escape(entry['file'])+'" alt="'+html.escape(entry['title'])+'"></a><figcaption><b>'+
                      html.escape(entry['title'])+'</b><p>'+html.escape(entry['caption'])+'</p></figcaption></figure>' for entry in entries)
    content = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{font-family:NanumGothic,"Malgun Gothic",sans-serif;max-width:1420px;margin:40px auto;padding:0 24px;background:#f4f7fb;color:#182e44}h1{font-size:28px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:24px}figure{margin:0;background:white;border:1px solid #dce7ef;border-radius:12px;overflow:hidden}img{width:100%;height:320px;object-fit:contain;background:#0d131d}figcaption{padding:20px;font-size:16px;line-height:1.7}b{color:#087b82}a{color:#087b82}</style><title>대표 사진과 피처맵</title>'''
    content += '<h1>'+html.escape(headline)+'</h1><p>대표 사진은 각 클래스의 고정 학습 원본 1장입니다. 그림을 클릭하면 전체 해상도로 열립니다. 채널별 대비 조절 그림은 보기용이며 실제 학습 값은 별도 NPZ 파일에 FP32로 저장합니다.</p><main>'+figures+'</main></html>'
    (folder/'index.html').write_text(content, encoding='utf-8')


def _save_bundle(model, train_records, root, run_id, sigma, selection=None):
    root = Path(root).resolve()
    from .reconstruction import tensor_digest
    current_model_sha256 = tensor_digest(model.state_dict())
    phase = 'best_model' if selection else 'before_training'
    directory = safe_path(root, f'대표이미지/블러_{int(sigma):03d}/{model.regime}/{phase}')
    representatives = _representatives(train_records)
    if selection:
        if selection.get('model_state_sha256') != current_model_sha256:
            raise ValueError('대표 피처맵 모델이 검증 최적 모델의 가중치와 다릅니다.')
        if (selection.get('run_id') != run_id or selection.get('sigma') != sigma
                or selection.get('regime') != model.regime):
            raise ValueError('대표 피처맵 실행 조건과 선정 모델 조건이 다릅니다.')
        verify_artifact(root, {'relative_path': selection['selected_checkpoint'], 'sha256': selection['checkpoint_sha256']})
    for row in representatives.values():
        for key, hash_key in (('path','byte_sha256'), ('unblurred_path','unblurred_sha256')):
            if file_sha256(safe_path(root,row[key])) != row[hash_key]:
                raise ValueError('대표 사진 입력이 저장된 파일 SHA와 다릅니다.')
    binding = {'run_id': run_id, 'sigma': sigma, 'regime': model.regime, 'phase': phase,
               'model_state_sha256': current_model_sha256,
               'selection': selection, 'representatives': {name: {key: row[key] for key in
                    ('id', 'source_id', 'source_group', 'byte_sha256', 'unblurred_sha256')} for name,row in representatives.items()}}
    manifest_path = directory/'manifest.json'
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text(encoding='utf-8'))
        if old.get('binding') != binding or not old.get('complete'):
            raise ValueError('기존 대표 사진의 실행/입력/선정 모델 기록이 다릅니다.')
        for item in old['artifacts']:
            verify_artifact(root, item)
        return {**old, 'artifact': artifact(root, manifest_path)}
    directory.mkdir(parents=True, exist_ok=True)
    files, records, entries = [], {}, []
    device = next(model.parameters()).device
    with preserve_classifier(model) as before, torch.no_grad(), torch.autocast(device_type=device.type, enabled=False):
        if selection and selection.get('model_state_sha256') != before:
            raise ValueError('대표 피처맵을 만드는 모델이 검증 최적 모델과 다릅니다.')
        for category, row in representatives.items():
            check_stop_requested(root)
            folder = directory/category
            folder.mkdir(parents=True, exist_ok=True)
            actual = _load_gray(row, 'path', 'byte_sha256', root, device)
            original = _load_gray(row, 'unblurred_path', 'unblurred_sha256', root, device)
            levels, proof = _capture(model, actual, bool(selection))
            reference, _ = _capture(model, original, False)
            shutil.copyfile(row['unblurred_path'], folder/'00_original_512.png')
            shutil.copyfile(row['path'], folder/'01_actual_blurred_512.png')
            stats = {}
            stats['conv1'] = _feature_grid(levels['conv1'][0], folder/'02_conv1_all64.png', label=f'{category} sigma={sigma} Conv1 FP32')
            stats['conv1_fixed_scale'] = _feature_grid(levels['conv1'][0], folder/'03_conv1_fixed_scale.png', label=f'{category} Conv1 common range', reference=reference['conv1'][0])
            for index, name in enumerate(LEVELS[1:], 4):
                if name in levels:
                    stats[name] = _feature_grid(levels[name][0], folder/f'{index:02d}_{name}.png', label=f'{category} {name}')
            # All channels at each saved level, not just the channels shown in the PNG.
            arrays = {name: tensor[0].numpy() for name,tensor in levels.items()}
            arrays['normalized_saved_png'] = ((actual-model.rgb_mean)/model.rgb_std)[0].cpu().numpy()
            np.savez_compressed(folder/'actual_feature_tensors_fp32.npz', **arrays)
            captions = []
            for stem, text in CAPTIONS.items():
                path = folder/(stem+'.png')
                if not path.exists():
                    continue
                title = f'{category} · σ={sigma} · '+stem
                explanation = text + f' 표본 ID: {row["id"]}. 원본 분류: {row["source_class"]}.'
                presentation = folder/(stem+'_설명포함.png')
                caption_info = captioned_image(path, presentation, title, explanation)
                entries.append({'file': path.relative_to(directory).as_posix(), 'title':title, 'caption':explanation})
                files.extend([artifact(root, path), artifact(root, presentation)])
                captions.append({'image': path.name, 'captioned_image': presentation.name, **caption_info})
            atomic_json(folder/'설명과수치.json', {'input':row,'pipeline_proof':proof,'layers':stats,'captions':captions,
                        'classifier_state_sha256':before,'selection':selection,
                        'NPZ_note':'FP32 full tensors for all saved channels; PNG contrast is display only'})
            files.extend([artifact(root, folder/'actual_feature_tensors_fp32.npz'), artifact(root, folder/'설명과수치.json')])
            records[category] = {'source_id':row['source_id'],'sample_id':row['id'],'pipeline_proof':proof,'layers':stats}
        # Include the predeclared canonical test reconstruction examples with captions.
        if selection:
            recon_dir = root/f'work/reconstruction/run_{run_id}/{model.regime}/sigma_{int(sigma)}'
            labels = {'original_target':'복원 정답인 블러 없는 원본', 'actual_blurred_input':'공개된 실제 블러 사진',
                      'mean_prior':'학습 원본 평균 영상만 이용한 기준 복원', 'copy_blurred':'블러 사진 그대로의 복원 기준',
                      'learned_decoder':'학습 세트로 훈련한 신경망 공격기의 원본 복원',
                      'whitebox_inverse':'Conv1/블러 연산을 알고 수행한 수학적 역복원'}
            for exposure in ('blurred_image','split_feature'):
                for category in ('OK','NG'):
                    source_folder = recon_dir/exposure/'examples'/category
                    if not source_folder.exists():
                        continue
                    destination = directory/'복원대표'/exposure/category
                    destination.mkdir(parents=True,exist_ok=True)
                    for source in sorted(source_folder.glob('*.png')):
                        path = destination/source.name
                        shutil.copyfile(source,path)
                        title = f'{category} · '+('블러 사진 공격' if exposure=='blurred_image' else 'Conv1 피처맵 공격')+' · '+labels.get(source.stem,source.stem)
                        caption = labels.get(source.stem,source.stem)+'. 고정한 시험 대표 1장의 결과이며, 검증 세트로 선택한 공격의 전체 시험 점수는 결과 JSON/CSV에서 확인합니다.'
                        presentation = destination/(source.stem+'_설명포함.png')
                        captioned_image(path,presentation,title,caption)
                        entries.append({'file':path.relative_to(directory).as_posix(),'title':title,'caption':caption})
                        files.extend([artifact(root,path),artifact(root,presentation)])
        _write_gallery(directory, entries, f'11차 · σ={sigma} · {model.regime} · '+('검증 최적 모델' if selection else '학습 전 초기 모델'))
        files.append(artifact(root,directory/'index.html'))
        manifest = {'binding':binding,'complete':True,'created_at':now_kst(),'representatives':records,
                    'classifier_state_sha256':before,'artifacts':files}
        atomic_json(manifest_path,manifest)
    return {**manifest,'artifact':artifact(root,manifest_path)}


def save_initial_preview(model, train_records, root, run_id, sigma):
    return _save_bundle(model,train_records,root,run_id,sigma)


def save_final_featuremaps(model, train_records, root, run_id, sigma, selection):
    return _save_bundle(model,train_records,root,run_id,sigma,selection)

