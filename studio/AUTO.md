# One-message video production

In a ChatGPT session with GitHub, Sound and code execution, send a message like this.

> Use Abhishek851092/cartclue skills/auto-video/SKILL.md. Make a Hindi short about why the sky looks red at sunset.

Or paste the script after the same instruction. In an active Cartclue workspace use **Cartclue Auto** followed by the topic or script. ChatGPT handles writing, storyboarding and Sound calls. The assistant then runs [the renderer](../tools/auto_video.py). Open the [workflow](../skills/auto-video/SKILL.md) for the exact job schema.

The Python stage measures each WAV, aligns graphics and phrase captions to speech, exports shot and cue sheets, mixes provided clips, normalizes the premix, encodes H.264/AAC with fast start and checks the result. It requires Pillow, fontconfig, FFmpeg with libx264 and Python 3.12. Use integer 24, 25, 30, 50 or 60 fps. All four graphics types are procedural. The signal is decorative. Scripts with many scenes take longer to render. Source clips start at their scene boundaries. Long effects are truncated and short beds end naturally. Review fades and language-specific font coverage.

The GitHub repository does not run ChatGPT or Sound by itself. A plain clone can render a prepared job with local audio. A topic alone requires an active assistant session, connected Sound and any required voice approvals. No automatic posting, footage sourcing, music or photoreal character animation is included.
