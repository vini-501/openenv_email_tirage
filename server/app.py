"""
HTTP wrapper for the Email Triage OpenEnv environment.
"""

from fastapi.responses import HTMLResponse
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


@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
      <head><title>Email Triage OpenEnv</title></head>
      <body>
        <h1>Email Triage OpenEnv</h1>
        <p>OpenEnv HTTP server is running.</p>
        <ul>
          <li><a href="/health">/health</a></li>
          <li><a href="/metadata">/metadata</a></li>
          <li><a href="/schema">/schema</a></li>
          <li><a href="/docs">/docs</a></li>
        </ul>
      </body>
    </html>
    """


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
