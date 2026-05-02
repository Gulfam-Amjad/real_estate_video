"""
audio.py
--------
Mix background music into the final video using moviepy.
All free tools — moviepy wraps ffmpeg internally.
"""

import os
import tempfile


def mix_audio_into_video(video_path: str, audio_path: str, output_path: str, video_duration: float):
    """
    Take a silent MP4 and a music file (MP3/WAV/OGG),
    trim or loop the music to match video duration, then merge.

    Args:
        video_path     : path to the silent input video
        audio_path     : path to the music file
        output_path    : where to save the final video with audio
        video_duration : duration of the video in seconds
    """
    try:
        from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip

        video = VideoFileClip(video_path)
        audio = AudioFileClip(audio_path)

        # If music is shorter than video, loop it
        if audio.duration < video_duration:
            loops_needed = int(video_duration / audio.duration) + 1
            from moviepy.editor import concatenate_audioclips
            audio = concatenate_audioclips([audio] * loops_needed)

        # Trim audio to exactly match video length and fade out last 2 seconds
        audio = audio.subclip(0, video_duration)
        audio = audio.audio_fadeout(min(2.0, video_duration * 0.1))

        final = video.set_audio(audio)
        final.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            logger=None,
            temp_audiofile=tempfile.mktemp(suffix=".m4a"),
        )
        video.close()
        audio.close()
        final.close()
        return True

    except Exception as e:
        print(f"[audio] Failed to mix audio: {e}")
        # If audio mixing fails, just copy the silent video to output
        import shutil
        shutil.copy(video_path, output_path)
        return False
