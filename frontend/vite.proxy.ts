// Side-effect-free proxy spec builder for the Vite dev/preview server.
//
// Kept separate from vite.config.ts so it can be unit-tested without loading
// the full Vite config (which uses Node-only __dirname for the @ alias).
//
// The SPA mounts at base /barnamehsaz/ and sends API calls like
//   /barnamehsaz/api/v1/health
// The proxy intercepts the /barnamehsaz/api prefix, strips the SPA mount
// prefix (/barnamehsaz) via pathRewrite, and forwards the remainder to the
// bare backend origin. This mirrors the Apache rule
//     ProxyPass /barnamehsaz/api/v1/  http://<backend>:8000/api/v1/
// WITHOUT repeating the path prefix in the target.
export const API_PROXY_PREFIX = "/barnamehsaz/api";

export interface ApiProxySpec {
  target: string;
  changeOrigin: boolean;
  pathRewrite: (reqPath: string) => string;
}

export function buildApiProxy(target: string): Record<string, ApiProxySpec> {
  return {
    [API_PROXY_PREFIX]: {
      target,
      changeOrigin: true,
      // /barnamehsaz/api/v1/health -> /api/v1/health  (strip SPA mount prefix)
      pathRewrite: (reqPath: string) => reqPath.replace(/^\/barnamehsaz/, ""),
    },
  };
}
