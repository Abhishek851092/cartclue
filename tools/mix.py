"""Combine cleared, supplied local audio clips. Dry run by default."""
import argparse, json, subprocess
from pathlib import Path
from studio import sample, validate, check

def graph(plan,base,output=None):
    validate(plan)
    check(plan['cues'],'No audio cues')
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-n']
    chains=[]
    for i,cue in enumerate(plan['cues']):
        check(cue.get('rights') in ('owned','licensed','public-domain'), 'Confirm rights for '+cue['id'])
        path=(base/cue['source']).resolve(strict=True)
        check(path.is_file() and path.suffix.lower() in ('.wav','.flac','.aif','.aiff','.mp3','.m4a','.ogg'),
              'Expected a local audio file')
        cmd+=['-i',str(path)]
        start=sample(plan,cue['start'],cue.get('offset_ms',0))
        length=sample(plan,cue['end'])-start
        trim=cue.get('trim_samples',0)
        check(type(trim)==int and trim>=0 and length>0,'Invalid source trim or empty sample window')
        chains.append(f'[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,'
                      f'atrim=start_sample={trim}:end_sample={trim+length},asetpts=PTS-STARTPTS,'
                      f"volume={cue.get('gain_db',0)}dB,adelay={start}S:all=1[a{i}]")
    end=sample(plan,plan['frames'])
    mix=''.join(f'[a{i}]' for i in range(len(chains)))
    chains.append(f'{mix}amix=inputs={len(chains)}:normalize=0:duration=longest,apad=whole_len={end},atrim=end_sample={end}[out]')
    cmd+=['-filter_complex',';'.join(chains),'-map','[out]']
    if output:
        check(output.suffix.lower()=='.wav' and not output.exists(),'Use a new WAV path')
        cmd+=['-c:a','pcm_f32le',str(output.resolve())]
    else:
        cmd+=['-f','null','-']
    return cmd

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    try:
        cmd=graph(json.loads(args.plan.read_text()),args.plan.parent,args.output)
        subprocess.run(cmd,check=True)
        print('Float premix written' if args.output else 'Decoded and mixed to null. No audio saved.')
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
