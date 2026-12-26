import { get as globalConfigGet } from "@vercel/global-config";

const HOP_BY_HOP_REQUEST = new Set([
  "connection",
  "content-length",
  "host",
  "keep-alive",
  "proxy-authenticate",
  "proxy-authorization",
  "te",
  "trailer",
  "transfer-encoding",
  "upgrade",
]);

const STRIP_RESPONSE_HEADERS = new Set([
  "connection",
  "content-encoding",
  "content-length",
  "keep-alive",
  "proxy-authenticate",
  "proxy-authorization",
  "set-cookie",
  "te",
  "trailer",
  "transfer-encoding",
  "upgrade",
]);

function jsonError(status, code, message) {
  return new Response(JSON.stringify({ code, message }), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

function normalizeBackendOrigin(raw) {
  if (typeof raw !== "string") return null;
  const trimmed = raw.trim().replace(/\/+$/, "");
  if (!trimmed) return null;
  try {
    const parsed = new URL(trimmed);
    if (!["http:", "https:"].includes(parsed.protocol)) return null;
    if (parsed.hostname.endsWith(".vercel.app")) return null;
    return parsed.origin;
  } catch {
    return null;
  }
}

export async function resolveBackendOrigin({
  env = process.env,
  readGlobalConfig = globalConfigGet,
} = {}) {
  const key = env.GLOBAL_CONFIG_BACKEND_KEY || "mizan_backend_url";
  if (env.GLOBAL_CONFIG || env.EDGE_CONFIG) {
    try {
      const fromConfig = await readGlobalConfig(key);
      const normalized = normalizeBackendOrigin(fromConfig);
      if (normalized) return normalized;
    } catch {
      // Fall through to BACKEND_URL env var if Global Config read fails temporarily.
    }
  }
  return normalizeBackendOrigin(env.BACKEND_URL);
}

export function buildUpstreamUrl(requestUrl, backendOrigin) {
  const incoming = new URL(requestUrl);
  let subPath = incoming.searchParams.get("__v1_path");
  const forwardParams = new URLSearchParams(incoming.searchParams);
  if (subPath !== null) {
    forwardParams.delete("__v1_path");
  } else {
    subPath = incoming.pathname.replace(/^\/v1\/?/, "");
  }
  const cleanSub = subPath.replace(/^\/+/, "");
  const query = forwardParams.toString();
  return `${backendOrigin}/v1${cleanSub ? `/${cleanSub}` : ""}${query ? `?${query}` : ""}`;
}

export function createProxyHandler(deps = {}) {
  const getEnv = deps.getEnv || (() => process.env);
  const fetchImpl = deps.fetchImpl || fetch;
  const readGlobalConfig = deps.readGlobalConfig || globalConfigGet;

  return async function fetchProxy(request) {
    const env = getEnv();
    const backendOrigin = await resolveBackendOrigin({ env, readGlobalConfig });
    if (!backendOrigin) {
      return jsonError(
        503,
        "BACKEND_UNCONFIGURED",
        "Backend server kampus belum terhubung di Global Config atau BACKEND_URL.",
      );
    }

    const upstreamUrl = buildUpstreamUrl(request.url, backendOrigin);
    const headers = new Headers();
    for (const [name, value] of request.headers.entries()) {
      const lower = name.toLowerCase();
      if (HOP_BY_HOP_REQUEST.has(lower) || lower.startsWith("x-vercel-")) continue;
      headers.set(name, value);
    }

    if (!headers.has("x-forwarded-proto")) {
      headers.set("x-forwarded-proto", "https");
    }
    const secret = (env.MIZAN_PROXY_SECRET || "").trim();
    if (secret) {
      headers.set("x-mizan-proxy-secret", secret);
    }

    const method = request.method.toUpperCase();
    const hasBody = method !== "GET" && method !== "HEAD";
    const body = hasBody ? await request.arrayBuffer() : undefined;

    let upstreamRes;
    try {
      upstreamRes = await fetchImpl(upstreamUrl, {
        method,
        headers,
        body,
        redirect: "manual",
        signal: AbortSignal.timeout(290_000),
      });
    } catch {
      return jsonError(
        502,
        "BACKEND_UNREACHABLE",
        "Backend server kampus sedang tidak dapat dijangkau. Coba ulangi beberapa detik lagi.",
      );
    }

    const resHeaders = new Headers();
    for (const [name, value] of upstreamRes.headers.entries()) {
      if (STRIP_RESPONSE_HEADERS.has(name.toLowerCase())) continue;
      resHeaders.set(name, value);
    }
    if (typeof upstreamRes.headers.getSetCookie === "function") {
      for (const cookie of upstreamRes.headers.getSetCookie()) {
        resHeaders.append("set-cookie", cookie);
      }
    } else if (upstreamRes.headers.has("set-cookie")) {
      resHeaders.append("set-cookie", upstreamRes.headers.get("set-cookie"));
    }

    const nullBodyStatus =
      upstreamRes.status === 204 ||
      upstreamRes.status === 205 ||
      upstreamRes.status === 304;
    return new Response(nullBodyStatus ? null : upstreamRes.body, {
      status: upstreamRes.status,
      statusText: upstreamRes.statusText,
      headers: resHeaders,
    });
  };
}

export default {
  fetch: createProxyHandler(),
};
