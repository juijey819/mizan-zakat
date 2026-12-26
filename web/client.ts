export const hosted = Boolean(document.querySelector('meta[name="remote"]'));
let base = hosted ? localStorage.getItem("mizan-api") || "" : "";
const sid =
  localStorage.getItem("mz-session") ||
  Array.from(crypto.getRandomValues(new Uint8Array(32)))
    .map((x) => x.toString(16).padStart(2, "0"))
    .join("");
if (hosted) localStorage.setItem("mz-session", sid);
export const connected = () => !hosted || !!base;
export const current = () => base;
export async function connect(raw: string, hash: string) {
  if (!raw) {
    localStorage.removeItem("mizan-api");
    base = "";
    return;
  }
  const url = new URL(raw);
  if (
    !["https:", "http:"].includes(url.protocol) ||
    (url.protocol !== "https:" &&
      !["localhost", "127.0.0.1"].includes(url.hostname))
  )
    throw Error("Gunakan alamat HTTPS atau server lokal.");
  const res = await fetch(url.origin + "/v1/health", {
    signal: AbortSignal.timeout(6000),
  });
  const info = await res.json();
  if (!info.engine_built || info.engine !== "Pellet" || info.sha256 !== hash)
    throw Error("Versi ontologi atau mesin tidak cocok dengan paket aktif (" + hash.slice(0, 12) + ").");
  base = url.origin;
  localStorage.setItem("mizan-api", base);
}
export async function api(
  path: string,
  data?: any,
  token = "",
  method = "POST",
) {
  if (!connected())
    throw Error("Sambungkan FastAPI untuk menjalankan penilaian baru.");
  const headers: Record<string, string> = {};
  if (data !== undefined) headers["Content-Type"] = "application/json";
  if (hosted) headers["X-Zakat-Session"] = sid;
  if (token) headers.Authorization = "Bearer " + token;
  let res: Response;
  try {
    res = await fetch(base + "/v1/" + path, {
      method:
        method === "DELETE" ? method : data === undefined ? "GET" : method,
      headers,
      body: data === undefined ? undefined : JSON.stringify(data),
    });
  } catch {
    throw Error("FastAPI tidak terjangkau. Periksa koneksi ke server.");
  }
  if (res.status === 204) return null;
  const out = await res.json();
  if (!res.ok)
    throw Error(out.message || out.detail || "Permintaan gagal");
  return out;
}
export const load = () =>
  fetch("/knowledge.json")
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error("knowledge.json unavailable"))))
    .catch(() => api("knowledge"));
export function save(name: string, obj: any) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" }),
  );
  link.download = name + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 8000);
}
export function format(v?: string) {
  if (!v) return "—";
  const [a, b] = String(v).split(".");
  const rest = b?.replace(/0+$/, "");
  return a.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (rest ? "," + rest : "");
}
