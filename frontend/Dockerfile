FROM public.ecr.aws/docker/library/node:24-alpine@sha256:a34ab6d7f6f4813f4d0c5469d74685604b962fbdbf5793a7bc7b4998ecb867c8 AS build
WORKDIR /src
RUN npm install --global pnpm@10.12.1
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
ENV VITE_API_MODE=same-origin
RUN pnpm run build

FROM public.ecr.aws/docker/library/nginx:stable-alpine@sha256:583b7f2fce1cdb8da5ad5c39ebd3c33b98b87d493190e548bdee1fa8c619c311
COPY nginx.conf /etc/nginx/nginx.conf.template
COPY --chmod=755 docker-entrypoint.sh /usr/local/bin/web-entrypoint.sh
COPY --from=build /src/dist /usr/share/nginx/html
ENV API_UPSTREAM=api:8080
USER nginx
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/web-entrypoint.sh"]
