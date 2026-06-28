import argparse
import sys

from generators.base_generator import LandingBuildOptions
from generators.landing_generator import LandingGenerator
from config import config
from logger import setup_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the LANDING builder.")

    parser.add_argument("--src", required=True)
    parser.add_argument("--css", required=True)
    parser.add_argument("--js", required=True)
    parser.add_argument("--output", required=False)
    parser.add_argument("--output-type", choices=config.output_types, default=config.default_output_type)

    return parser.parse_args()


def create_build_options(args: argparse.Namespace) -> LandingBuildOptions:
    output_file = args.output if args.output else config.default_output_file
    return LandingBuildOptions(
        source_path=config.landings_dir / args.src,
        css_path=config.css_dir / args.css,
        js_path=config.js_dir / args.js,
        output_path=config.output_dir / output_file,
        output_type=args.output_type
    )


def main() -> int:
    log = setup_logging()
    log.debug('Consumer invoked | args=%s', ' '.join(sys.argv[1:]))

    args = parse_args()
    options = create_build_options(args)
    log.debug(
        'Build options created | src=%s css=%s js=%s output=%s type=%s',
        options.source_path, options.css_path, options.js_path, options.output_path, options.output_type
    )

    LandingGenerator(options).run()
    log.debug('Generation complete | output=%s', options.output_path)

    return 0


if __name__ == "__main__":
    sys.exit(main())
    
