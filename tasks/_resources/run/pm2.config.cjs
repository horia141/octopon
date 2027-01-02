// The processes of a local instance. `run:srv` starts them, and sets what is read here.

const path = require("node:path");

const { env } = process;

// pnpm puts the programs of every package here.
const BIN = path.resolve(__dirname, "../../../node_modules/.bin");

const POSTGRES_DB_URL = `postgresql://octopon:${env.POSTGRES_PASSWORD}@127.0.0.1:${env.POSTGRES_PORT}/octopon`;
const REDIS_URL = `redis://:${env.REDIS_PASSWORD}@127.0.0.1:${env.REDIS_PORT}`;
const APP_SOURCES_PATH = `${env.RUN_FOLDER}/appsources`;
const RUNS_PATH = `${env.RUN_FOLDER}/runs`;
// Whether agents work in containers. Those have no network, and only the sockets in this volume.
const IN_CONTAINERS = env.AGENT_HOST === "docker";
const SOCKETS_VOLUME = `octopon-${env.INSTANCE}-sockets`;
// What waits for the server, as only that migrates the database.
const WAIT_FOR_SERVER = `trap exit INT
  until curl --silent --fail --output /dev/null --noproxy '*' \
  http://127.0.0.1:${env.WEBAPI_PORT}/healthz; do sleep 1; done`;

// Where a process writes what it says. The first has all of it, and is for us. The screen of pm2
// reads the other two when it opens, or it would not have what was said before that.
function logs(name) {
  return {
    log_file: `${env.RUN_FOLDER}/${name}.log`,
    out_file: `${env.RUN_FOLDER}/pm2/${name}.out`,
    error_file: `${env.RUN_FOLDER}/pm2/${name}.err`,
  };
}

// A process that is a Docker container, and stops when the process does.
function container(name, { image, command = [], port, volumes, variables = {}, options = [] }) {
  return {
    name: `octopon:${env.INSTANCE}:${name}`,
    interpreter: "none",
    script: "docker",
    args: [
      "run",
      "--rm",
      `--name=octopon-${env.INSTANCE}-${name}`,
      ...options,
      // Only for this machine.
      ...(port ? [`--publish=127.0.0.1:${port}`] : []),
      ...volumes.map((volume) => `--volume=${volume}`),
      // Only the names, as others on this machine can see what programs are started with.
      ...Object.keys(variables).map((key) => `--env=${key}`),
      image,
      ...command,
    ],
    env: variables,
    ...logs(name),
    // Time to write everything to disk, before it is killed.
    kill_timeout: 15000,
    // If it cannot even start, that is not going to change by itself.
    max_restarts: 3,
  };
}

// What a container writes to a folder of this machine belongs to this user.
const AS_THIS_USER = env.CONTAINER_USER ? [`--user=${env.CONTAINER_USER}`] : [];

// A Python program of ours, which starts again when its code changes, or that below it.
function program(name, { folder, main, code, variables, first = ":" }) {
  return {
    name: `octopon:${env.INSTANCE}:${name}`,
    cwd: folder,
    interpreter: "none",
    script: "bash",
    // Only Python, as the core has the TypeScript of the sites too.
    args: [
      "-c",
      `${first}
       exec python -m watchfiles --filter python ${main} . ${code.join(" ")}`,
    ],
    ...logs(name),
    // Only watchfiles is told to stop, and it stops the program. It gives that 5 seconds.
    treekill: false,
    kill_timeout: 8000,
    max_restarts: 3,
    env: { INSTANCE: env.INSTANCE, ...variables },
  };
}

// A Python program of ours that does its work and stops, which pm2 starts again by the clock of
// this machine.
function job(name, { folder, main, schedule, variables }) {
  return {
    name: `octopon:${env.INSTANCE}:${name}`,
    cwd: folder,
    interpreter: "none",
    script: "bash",
    args: [
      "-c",
      `${WAIT_FOR_SERVER}
       exec python -m ${main}`,
    ],
    ...logs(name),
    autorestart: false,
    cron_restart: schedule,
    env: { INSTANCE: env.INSTANCE, ...variables },
  };
}

// A site of ours. React Router shows a change to its code by itself.
function site(name, { folder, variables }) {
  return {
    name: `octopon:${env.INSTANCE}:${name}`,
    cwd: folder,
    interpreter: "none",
    script: `${BIN}/react-router`,
    args: ["dev"],
    ...logs(name),
    max_restarts: 3,
    env: { INSTANCE: env.INSTANCE, ...variables },
  };
}

module.exports = {
  // Each is before what it uses, as they are stopped in this order.
  apps: [
    site("landing", {
      folder: "src/landing",
      variables: {
        PORT: env.LANDING_PORT,
        WEBUI_URL: `http://127.0.0.1:${env.WEBUI_PORT}`,
      },
    }),
    site("webui", {
      folder: "src/webui",
      variables: {
        PORT: env.WEBUI_PORT,
        WEBUI_URL: `http://127.0.0.1:${env.WEBUI_PORT}`,
        WEBAPI_SERVER_HOST: "127.0.0.1",
        WEBAPI_SERVER_PORT: env.WEBAPI_PORT,
        AUTH_PROVIDER: env.AUTH_PROVIDER,
        NOTIFICATIONS: env.NOTIFICATIONS,
        AGENT: env.AGENT,
        HOSTED_GLOBAL_WEBUI_URL: env.HOSTED_GLOBAL_WEBUI_URL,
      },
    }),
    job("clear-abandoned-users", {
      folder: "src/webapi/clear-abandoned-users-do-all",
      main: "octopon.webapi_clear_abandoned_users_do_all.main",
      schedule: "0 4 * * *",
      variables: { AUTH_PROVIDER: env.AUTH_PROVIDER, POSTGRES_DB_URL },
    }),
    job("sync-google-user-data", {
      folder: "src/webapi/sync-google-user-data-do-all",
      main: "octopon.webapi_sync_google_user_data_do_all.main",
      schedule: "0 5 * * *",
      variables: { AUTH_PROVIDER: env.AUTH_PROVIDER, POSTGRES_DB_URL },
    }),
    job("sync-apple-user-data", {
      folder: "src/webapi/sync-apple-user-data-do-all",
      main: "octopon.webapi_sync_apple_user_data_do_all.main",
      schedule: "0 6 * * *",
      variables: { AUTH_PROVIDER: env.AUTH_PROVIDER, POSTGRES_DB_URL },
    }),
    job("gc", {
      folder: "src/webapi/gc-do-all",
      main: "octopon.webapi_gc_do_all.main",
      schedule: "0 3 * * *",
      variables: { POSTGRES_DB_URL, APP_SOURCES_PATH, RUNS_PATH },
    }),
    job("finish-apps", {
      folder: "src/webapi/finish-apps-do-all",
      main: "octopon.webapi_finish_apps_do_all.main",
      schedule: "0 * * * *",
      variables: { POSTGRES_DB_URL, APP_SOURCES_PATH },
    }),
    program("runs", {
      folder: "src/webapi/runs",
      main: "octopon.webapi_runs.main.run",
      code: ["../../agent-worker", "../../core", "../../alib/py/framework"],
      variables: {
        NOTIFICATIONS: env.NOTIFICATIONS,
        AGENT: env.AGENT,
        HOSTED_GLOBAL_WEBUI_URL: env.HOSTED_GLOBAL_WEBUI_URL,
        POSTGRES_DB_URL,
        REDIS_URL,
        APP_SOURCES_PATH,
        RUNS_PATH,
        AGENT_HOST: env.AGENT_HOST,
        AGENT_REDIS_URL: IN_CONTAINERS
          ? "unix:///sockets/redis.sock"
          : `redis://127.0.0.1:${env.REDIS_PORT}`,
        AGENT_IMAGE: env.AGENT_IMAGE,
        AGENT_SOCKETS_VOLUME: SOCKETS_VOLUME,
      },
      first: WAIT_FOR_SERVER,
    }),
    program("webapi", {
      folder: "src/webapi/srv",
      main: "octopon.webapi.main.main",
      code: ["../../core", "../../alib/py/framework"],
      variables: {
        HOST: "127.0.0.1",
        PORT: env.WEBAPI_PORT,
        AUTH_PROVIDER: env.AUTH_PROVIDER,
        EMAIL_VERIFICATION_STRATEGY: env.EMAIL_VERIFICATION_STRATEGY,
        NOTIFICATIONS: env.NOTIFICATIONS,
        AGENT: env.AGENT,
        HOSTED_GLOBAL_WEBUI_URL: env.HOSTED_GLOBAL_WEBUI_URL,
        POSTGRES_DB_URL,
        REDIS_URL,
        APP_SOURCES_PATH,
        RUNS_PATH,
      },
    }),
    container("postgres", {
      image: `postgres:${env.POSTGRES_VERSION}`,
      port: `${env.POSTGRES_PORT}:5432`,
      // Since 18 the image wants the folder above the data.
      volumes: [`${env.RUN_FOLDER}/pgdata:/var/lib/postgresql`],
      options: AS_THIS_USER,
      variables: {
        POSTGRES_USER: "octopon",
        POSTGRES_PASSWORD: env.POSTGRES_PASSWORD,
        POSTGRES_DB: "octopon",
      },
    }),
    container("redis", {
      image: `redis:${env.REDIS_VERSION}`,
      port: `${env.REDIS_PORT}:6379`,
      // That has its password, and has it on a socket too, for the containers that agents work in.
      command: ["redis-server", "/etc/redis.conf"],
      volumes: [
        `${env.RUN_FOLDER}/redisdata:/data`,
        `${env.RUN_FOLDER}/redis.conf:/etc/redis.conf:ro`,
        `${SOCKETS_VOLUME}:/sockets`,
      ],
      options: AS_THIS_USER,
    }),
    // The only way that agents in containers have to the internet.
    ...(IN_CONTAINERS
      ? [
          container("outside", {
            image: env.AGENT_IMAGE,
            command: ["/opt/octopon/venv/bin/python", "-m", "octopon.agent_worker.outside"],
            volumes: [`${SOCKETS_VOLUME}:/sockets`],
            variables: { AGENT_PLACES: env.AGENT_PLACES },
            options: ["--init", "--cap-drop=ALL", "--security-opt=no-new-privileges"],
          }),
        ]
      : []),
  ],
};
