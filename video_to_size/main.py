import argparse
import ffmpeg
import os


def calculate_bitrate(input_file, target_size_mb, audio_bitrate=128):
    probe = ffmpeg.probe(input_file)
    duration = float(probe["format"]["duration"])
    total_bitrate = (target_size_mb * 8000) / duration  # in kbps
    video_bitrate = int(total_bitrate - audio_bitrate)
    return video_bitrate


def encode_video(input_file, output_file, target_size_mb, audio_bitrate=128):
    try:
        video_bitrate = calculate_bitrate(
            input_file,
            target_size_mb,
            audio_bitrate
        )
        (
            ffmpeg
            .input(input_file)
            .output(
                output_file,
                vcodec="libsvtav1",
                acodec="libopus",
                **{
                    "b:v": f"{video_bitrate}k",
                    "b:a": f"{audio_bitrate}k"
                }
            )
            .run()
        )
    except Exception as e:
        print(e)
        raise


def main():
    parser = argparse.ArgumentParser(
        description="Encode a video to AV1 to a target file size")
    parser.add_argument("input", help="Input video file path")
    parser.add_argument("output", help="Output video file path")
    parser.add_argument("size", type=float, help="Target file size in MB")
    parser.add_argument("--audio-bitrate", type=int, default=128,
                        help="Audio bitrate in kbps (default: 128)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        raise FileNotFoundError(f"Input file {args.input} does not exist.")

    encode_video(args.input, args.output, args.size,
                 args.audio_bitrate)


if __name__ == "__main__":
    main()
