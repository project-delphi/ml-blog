# The series in a container: the pinned packages, the pinned Quarto and the stored results.
# The pages use the blog's theme and widget kit, so build it from the root of the blog:
#
#   docker build -f posts/model-fit-scaling/Dockerfile -t model-fit-scaling .
#   docker run --name fit model-fit-scaling           # tests, then the pages, then their links
#   docker cp fit:/blog/posts/model-fit-scaling/_site .
#   docker run --rm model-fit-scaling make smoke REPLACE=1   # every sweep at toy size
FROM python:3.12-slim-bookworm

# LightGBM needs libgomp1, and the tests of the widgets need Node.js.
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl libgomp1 make nodejs \
 && rm -rf /var/lib/apt/lists/*

ARG QUARTO_VERSION=1.6.40
RUN arch="$(dpkg --print-architecture)" \
 && case "$arch" in \
      amd64) sum=13dbf435501b6e0405590904a815f6fb9d53f4adca9e124d836940b4d38baa8f ;; \
      arm64) sum=57bff7d19b63d7aa2f0996a446e28f675c9392f5b453eec3f0827fc4c9debf52 ;; \
      *) echo "no Quarto package for $arch"; exit 1 ;; \
    esac \
 && curl -fsSL -o /tmp/quarto.deb "https://github.com/quarto-dev/quarto-cli/releases/download/v${QUARTO_VERSION}/quarto-${QUARTO_VERSION}-linux-${arch}.deb" \
 && echo "$sum  /tmp/quarto.deb" | sha256sum -c - \
 && dpkg -i /tmp/quarto.deb \
 && rm /tmp/quarto.deb

WORKDIR /blog/posts/model-fit-scaling
COPY posts/model-fit-scaling/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && python -m ipykernel install --name model-fit-scaling-blog

COPY . /blog
# The Makefile looks for bin/python in here instead of in a virtual environment.
ENV VENV=/usr/local
CMD ["make", "test", "render", "check-links"]
