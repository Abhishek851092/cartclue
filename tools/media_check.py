"""Read-only first-stream QC. No file is rendered. Warnings are review prompts."""
import argparse, json, math, re, subprocess
from pathlib import Path
from studio import rate, validate

def run(cmd):
    return subprocess.run(cmd,check=True,capture_output=True,text=True)

def inspect(path,p=None):
    if p is not None:
        validate(p)
    path=path.resolve(strict=True)
    streams=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',str(path)]).stdout)['streams']
    video=next((s for s in streams if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic')),None)
    audio=next((s for s in streams if s['codec_type']=='audio'),None)
    issues=[]
    result=dict(file=path.name,warnings=issues)
    cmd=['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-i',str(path)]
    if video:
        hz=rate(video['avg_frame_rate'] if video.get('avg_frame_rate')!='0/0' else video['r_frame_rate'])
        size=[video['width'],video['height']]
        result.update(size=size,fps=str(hz),frames=video.get('nb_frames'),duration=video.get('duration'))
        if p:
            if size!=p['size']: issues.append('Coded dimensions differ')
            if rate(p['fps'])!=hz: issues.append('Average frame rate differs')
            if video.get('nb_frames') and int(video['nb_frames'])!=p['frames']: issues.append('Frame count differs')
            if video.get('duration') and abs(float(video['duration'])-float(p['frames']/rate(p['fps'])))>1/float(hz):
                issues.append('Picture duration differs')
        log=run(cmd+['-map',f"0:{video['index']}",'-vf',
            'scale=320:-2,freezedetect=n=-50dB:d=1,blackdetect=d=0.4:pic_th=0.98',
            '-an','-f','null','-']).stderr
        result['freeze_starts_s']=[float(t) for t in re.findall(r'freeze_start: ([0-9.]+)',log)]
        result['black_starts_s']=[float(t) for t in re.findall(r'black_start:([0-9.]+)',log)]
        if result['freeze_starts_s'] or result['black_starts_s']: issues.append('Review detected holds or black intervals')
    elif p: issues.append('Missing picture')
    if p and bool(audio)!=p['audio']: issues.append('Audio presence differs')
    if not audio and not video: raise ValueError('No picture or audio')
    if audio:
        result.update(channels=audio['channels'],sample_rate=int(audio['sample_rate']))
        log=run(cmd+['-map',f"0:{audio['index']}",'-af','ebur128=peak=true:framelog=verbose',
                     '-vn','-f','null','-']).stderr.split('Summary:')[-1]
        for field,pattern in [('lufs',r'I:\s+([-0-9.]+) LUFS'),('lra_lu',r'LRA:\s+([0-9.]+) LU'),
                              ('dbtp',r'Peak:\s+([-0-9.]+|-inf) dBFS')]:
            m=re.search(pattern,log)
            if not m: raise ValueError('Missing FFmpeg measurement '+field)
            result[field]=None if m[1]=='-inf' else float(m[1])
        if result['dbtp'] is None: issues.append('Digital silence')
        if p:
            if result['dbtp'] is not None and result['dbtp']>p['max_dbtp']: issues.append('Peak above brief')
            if p['target_lufs'] is not None and abs(result['lufs']-p['target_lufs'])>1:
                issues.append('Loudness outside brief by more than 1 LU')
        if video:
            for key in ['start_time','duration']:
                if all(s.get(key) is not None for s in (audio,video)):
                    delta=float(audio[key])-float(video[key])
                    result['audio_minus_video_'+key+'_ms']=round(delta*1000,3)
                    if abs(delta)>1/float(hz): issues.append(key+' differs by more than a frame')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    parser.add_argument('--plan',type=Path)
    parser.add_argument('--strict',action='store_true')
    args=parser.parse_args()
    try:
        report=inspect(args.file,json.loads(args.plan.read_text()) if args.plan else None)
    except subprocess.CalledProcessError as err:
        parser.error(err.stderr[-700:])
    print(json.dumps(report,indent=2))
    if args.strict and report['warnings']: raise SystemExit(2)
