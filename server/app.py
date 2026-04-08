"""
HTTP wrapper for the Email Triage OpenEnv environment.
"""

from openenv.core.env_server.http_server import create_app

from env.environment import EmailEnv
from env.models import Action, Observation

app = create_app(
    EmailEnv,
    Action,
    Observation,
    env_name="email-triage-env",
    max_concurrent_envs=1,
)


def main(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn

    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.port == 8000:
        main()
    else:
        main(port=args.port)
