"""Create release notes from completed audits. No completion record is written until the checks exist and agree."""
from job import *
from pathlib import Path
from shotdefs import bounds,NAMES
from sourceaudit import sha
import shutil,sys,csv,json
def text_report():
    validation=read('checks/endcheck')
    q=validation['quality']
    main,mute=validation['versions']
    png=read('checks/png_proof')
    motion=read('checks/publish')
    logged=read('checks/framesources')
    assert len(logged)==11 and sum(v['frames']for v in logged.values())==6960
    assert main['elementary_stream_sha256']==mute['elementary_stream_sha256']
    assert all(sha(PROJECT/r['file'])==r['sha256']for r in [main,mute])
    assert main['frames']==mute['frames']==motion['frames']==png['scanned']==png['unique']==q['frames']==6960
    assert png['embedded_match']==6960
    assert not png['duplicates'] and not motion['dupes'] and not q['black_segments']
    close=read('checks/summarybvh');animated=read('checks/airborne')
    dyn_sum=sum(v['total']for v in animated.values());dyn_n=sum(v['evaluations']for v in animated.values())
    assert not any(v['near']for v in animated.values())
    short=min(v['closest'][0]for v in animated.values())
    collisions=[json.loads(p.read_text(encoding='utf8'))for p in (ROOT/'collision').glob('stat_*.json')]
    assert len(collisions)==close['groups'] and sum(v['hits']for v in collisions)==0
    traced=read('checks/view-1');unpacked=read('checks/copy-1')
    assert traced['frames']==6960 and not unpacked['missing'] and len(unpacked['updated'])==7
    assert all(read('rooms/copy'+h)['copy']for h in 'TZBJ')
    refs=[read(f'checks/shot{j:02d}')for j in range(11)]
    for j,record in enumerate(refs):
        assert record['range']==list(bounds(j))and not record['missing']
        assert record['path']==f'{j+1:02d}_{NAMES[j]}.blend'
    edges=read('footage/together/seams')
    assert len(edges)==len(motion['joins'])==10
    assert [r['frame']for r in edges]==[t[1]for t in motion['joins']]==[bounds(j)[0]for j in range(1,11)]
    worst=max(edges,key=lambda t:t['count'])
    web=read('checks/web_release_movie')
    gallery=read('checks/web_release_rooms')
    assert web[0]==['format',1920,1080,116] and web[1]=='rate'
    assert web[-1]==gallery[-1]=='Passed'
    jumps=[item for item in web if item[0]=='seek']
    assert len(jumps)==64 and all(abs(x[2]-x[1])<.07 for x in jumps)
    assert len(gallery)==13 and len({item[1] for item in gallery[:-1]})==12
    notice=(ROOT/'handbook.md').read_text(encoding='utf8').split('\n\n')[1].strip()
    r=['# 宫阙四时 · 成片与工程校验','',notice,'',
       '## 播放文件','',
       '| 文件 | 画面 | 时长 | 音轨 | 大小 |',
       '| --- | --- | --- | --- | --- |']
    for v in (main,mute):
        a=f"AAC，{int(v['sample_rate']/1000)} kHz，双声道"if 'audio'in v else'无'
        r.append(f"| [{v['file']}](../{v['file']}) | {v['frames']:,} 帧 · 60 fps | {v['seconds']:.3f} 秒 | {a} | {v['bytes']/1e6:.2f} MB |")
    r.extend(['',
       '两版均为 1920 × 1080 逐行画面，H.264 High、YUV 4:2:0、BT.709。均从零时刻开始，索引位于文件前部。',
       '',
       '## 逐帧读回','',
       f"- 已逐块读取和校验 {png['scanned']:,} 份 PNG。内嵌帧号和 Cycles 采样数与文件名、渲染记录逐一相符。每帧都有独立的图像数据，未发现缺号、损坏或连续复用同一张图。",
       '- 两个 MP4 都已完整解码。逐帧检查了分辨率、时间戳和损坏标志。两版压缩视频流的 SHA-256 一致，音轨只出现在有声版中。',
       f"- 以同一 BT.709 转换后的源帧作基准，逐帧比较解码结果。平均 SSIM 为 {q['mean_ssim']:.5f}，平均 PSNR 为 {q['mean_psnr_db']:.2f} dB。最低 SSIM 出现在第 {q['min_ssim_frame']:,} 帧，为 {q['min_ssim']:.5f}。这些指标反映编码差异，不能证明历史还原的精确程度。",
       f"- 未检出全黑段。检测阈值为画面至少 99.9% 落入近黑范围并持续 0.04 秒。解码后逐帧对比缩图，未检出相邻画面完全重复。",
       f"- 有声音轨从 {main['audio_start']} 开始，轨道标注时长 {main['audio_seconds']:.3f} 秒。EBU R128 综合响度为 {q['integrated_lufs']:.1f} LUFS，真峰值为 {q['true_peak_dbtp']:.1f} dBTP。",
       '',
       '## 飞行与接缝','',
       f"- 总装相机的 {traced['frames']:,} 帧位置、旋转与焦距逐帧和原始轨迹比对。累计航程 {traced['distance']:,.2f} 米，最大位置读回偏差 {traced['position_error']*1000:.4f} 毫米。这里度量的是数字轨迹的存储误差。",
       f"- 在 {close['groups']} 组静态物件中检查了 {close['points']:,} 个轨迹位置，最大采样间隔 {close['maxGap']*100:.2f} 厘米。没有检出相机轨迹与受检静态网格相交。最近采样距离约 {close['nearest'][0][0]:.3f} 米，在 {close['nearest'][0][1]:.2f} 秒附近。",
       f"- 动态花叶、飞燕、雪片等 {dyn_sum} 个对象做了 {dyn_n:,} 次保守距离检查，最近一组的估计下界约 {short[0]:.3f} 米，在 {short[1]:.2f} 秒附近。该结果不表示所有场景构件之间均无重合。",
       f"- 11 个分镜使用相同的全片时间轴。以 896 × 504 测试图在 10 个交接点分别比较两份工程的同一帧。对各图做轻度高斯模糊后，亮度加权绝对差超过 19/255 的像素最多为 {worst['size']:,} 个像素中的 {worst['count']} 个。下表同时列出成片交接处的自然帧间变化。",
       '',
       '| 进入镜段 | 首帧 | 同帧测试差异像素 | 成片前后帧的平均灰度差（0–255） |',
       '| --- | ---: | ---: | ---: |'])
    for st,m in zip(edges,motion['joins']):
        r.append(f"| {NAMES[m[0]]} | {m[1]} | {st['count']} | {m[2]:.3f} |")
    r.extend(['',
       '同帧测试检查的是不同分镜文件载入的几何、环境与光线能否接上。成片相邻两帧的相机位置本来就不同，表中最后一列按 192 × 108 缩图计算，会随速度和光线变化。',
       '',
       '## 工程移位检查','',
       f"- 将 Blender 工程、构件库和 HDR 文件从压缩包解到另一目录，在 {unpacked['version']} 中禁用文件自动脚本后加载总装。场景有 {unpacked['objects']:,} 个对象，解析到 {len(unpacked['libraries'])} 个链接库、{len(unpacked['skies'])} 张外部 HDR 天光和 {unpacked['markers']} 个时间轴标记。未发现缺失资源。内置混音与封装前的 WAV 校验值相同。",
       '- 11 个分镜已在解压副本中逐一打开并核对链接，分段相机的位置、旋转与焦距逐帧比对通过。四个殿内细览工程已在同一副本中重开，十二个机位与各自静帧的相机名称、帧号相符。所需文件见[工程依赖表](工程依赖.csv)。',
       '- 制作时核对了六份输入文件，公开版使用清理路径的副本。原件信息见[原件装配记录](原件装配记录.csv)，分段实际采样数见[成片渲染参数](成片渲染参数.csv)。',
       '',
       '## 离线导览','',
       f"- 在桌面浏览器中从本地打开[飞行导览](../飞行导览.html)。用有声成片测试原速、半速和 {len(jumps)} 次跳转，覆盖四季、10 个地图位置及 23 个沿途看点。向前和向后切换时，检查播放位置、季节、标题、累计航程和焦距显示。",
       '- [殿内细览](../殿内细览/细览.html)的十二张图片均以 1920 × 1080 解码，原图链接和选中位置相符。四座殿堂的切换、缩略图选取、前后翻页及键盘切换测试通过。',
       '',
       '## SHA-256','',
       '[文件校验清单](文件校验.sha256)按工程根目录的相对路径列出了压缩包内其余文件的 SHA-256。','',
       '以下是完整文件的校验值，复制后可以据此复查。',''])
    for v in (main,mute):
        r.extend([v['file'],'','`'+v['sha256']+'`',''])
    r.extend(['两版共有的视频流校验值，按解码参数及视频包顺序计算','','`'+main['elementary_stream_sha256']+'`',''])
    from rejoins import verify as check_rejoins
    joins=check_rejoins(master=True)
    if joins:
        place=r.index('## 工程移位检查')
        additions=['### 同一镜段内的分批出图','',
          '以下位置在同一段内分批渲染。每次从下一张未完成的画面开始，保留此前已成像的文件。表中将接续处的平均灰度差与前后各六次相邻帧变化的中位数对比。均采用 192 × 108 缩图，数值越高表示画面变化越大。','',
          '| 镜段 | 接续帧号 | 原图接续处 | 原图周边中位数 | 成片接续处 | 成片周边中位数 |',
          '| --- | --- | ---: | ---: | ---: | ---: |']
        for x in joins:
            raw=x['raw'];mp4=x['mp4'];i=x['frame']
            additions.append(f"| {NAMES[x['shot']]} | {i-1} → {i} | {raw['delta']:.3f} | {raw['median']:.3f} | {mp4['delta']:.3f} | {mp4['median']:.3f} |")
        r[place:place]=additions+['']
    return '\n'.join(r)
if __name__=='__main__':
    from dependencies import record
    record()
    guide=text_report()
    (PROJECT/'资料'/'成片校验.md').write_text(guide,encoding='utf8',newline='\n')
    shutil.copyfile(ROOT/'handbook.md',PROJECT/'制作说明.md')
    print('成片校验',len(guide))
