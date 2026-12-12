// Side-effect-free proxy spec builder for the Vite dev/preview server.
//
// Kept separate from vite.config.ts so it can be unit-tested without loading
// the full Vite config (which uses Node-only __dirname for the @ alias).
//
// The SPA mounts at base /barnamehsaz/ and sends API calls like
//   /barnamehsaz/api/v1/health
// Vite's proxy (server.proxy / preview.proxy) matches the request against the
// key below, then (Vite runtime) does:  req.url = opts.rewrite(req.url)  and
// forwards req.url to target.  We use Vite's REAL `rewrite` option (not
// http-proxy's pathRewrite, which Vite does NOT apply).  Stripping the SPA
// mount prefix makes /barnamehsaz/api/v1/health reach the bare backend as
// /api/v1/health.  Do NOT repeat the /api/v1 prefix in the target.
export const API_PROXY_PREFIX = "/barnamehsaz/api";

export interface ApiProxySpec {
  target: string;
  changeOrigin: boolean;
  /** Vite's real proxy option: rewrite the outgoing request path. */
  rewrite?: (path: string) => string;
}

export function buildApiProxy(target: string): Record<string, ApiProxySpec> {
  return {
    [API_PROXY_PREFIX]: {
      target,
      changeOrigin: true,
      // /barnamehsaz/api/v1/health -> /api/v1/health  (strip SPA mount prefix)
      rewrite: (path: string) => path.replace(/^\/barnamehsaz/, ""),
    },
  };
}
