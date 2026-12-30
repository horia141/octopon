// The processes of a local instance. `run:srv` starts them, and sets what is read here.

const { env } = process;

// A process that is a Docker container, and stops when the process does.
function container(name, { image, port, data, variables = {} }) {
  return {
    name: `octopon:${env.INSTANCE}:${name}`,
    interpreter: "none",
    script: "docker",
    args: [
      "run",
      "--rm",
      `--name=octopon-${env.INSTANCE}-${name}`,
      ...(env.CONTAINER_USER ? [`--user=${env.CONTAINER_USER}`] : []),
      // Only for this machine, as the password is no secret.
      `--publish=127.0.0.1:${port}`,
      `--volume=${env.RUN_FOLDER}/${data}`,
      ...Object.entries(variables).map(([key, value]) => `--env=${key}=${value}`),
      image,
    ],
    log_file: `${env.RUN_FOLDER}/${name}.log`,
    out_file: "/dev/null",
    error_file: "/dev/null",
    // Time to write everything to disk, before it is killed.
    kill_timeout: 15000,
    // If it cannot even start, that is not going to change by itself.
    max_restarts: 3,
  };
}

module.exports = {
  apps: [
    container("postgres", {
      image: `postgres:${env.POSTGRES_VERSION}`,
      port: `${env.POSTGRES_PORT}:5432`,
      // Since 18 the image wants the folder above the data.
      data: "pgdata:/var/lib/postgresql",
      variables: {
        POSTGRES_USER: "octopon",
        POSTGRES_PASSWORD: "secret",
        POSTGRES_DB: "octopon",
      },
    }),
    container("redis", {
      image: `redis:${env.REDIS_VERSION}`,
      port: `${env.REDIS_PORT}:6379`,
      data: "redisdata:/data",
    }),
  ],
};
