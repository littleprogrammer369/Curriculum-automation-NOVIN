import { describe, it, expect } from "vitest";
import { buildApiProxy, API_PROXY_PREFIX } from "../vite.proxy";

// These assertions check the REAL Vite proxy `rewrite` option (the property
// Vite's viteProxyMiddleware applies as `req.url = opts.rewrite(req.url)`),
// not a custom helper. Confirmed against the live preview proxy in Phase 10.3.
describe("Vite preview proxy `rewrite` option (hotfix)", () => {
  it("rewrites /barnamehsaz/api/v1/health to /api/v1/health for the bare backend", () => {
    const proxy = buildApiProxy("http://backend:8000");
    expect(API_PROXY_PREFIX).toBe("/barnamehsaz/api");
    const spec = proxy[API_PROXY_PREFIX];
    expect(spec).toBeDefined();
    // target is the BARE origin — the /api/v1 prefix must NOT be repeated in it
    expect(spec.target).toBe("http://backend:8000");
    expect(spec.target).not.toContain("/api/v1");
    // the REAL Vite `rewrite` option strips the SPA mount prefix
    expect(typeof spec.rewrite).toBe("function");
    expect(spec.rewrite!("/barnamehsaz/api/v1/health")).toBe("/api/v1/health");
    expect(spec.rewrite!("/barnamehsaz/api/v1/phase2/cycles/7")).toBe("/api/v1/phase2/cycles/7");
    // end-to-end path that reaches the bare backend
    const out = spec.target + spec.rewrite!("/barnamehsaz/api/v1/health");
    expect(out).toBe("http://backend:8000/api/v1/health");
  });

  it("never doubles the /api/v1 prefix (request + target)", () => {
    const proxy = buildApiProxy("http://backend:8000");
    const spec = proxy[API_PROXY_PREFIX];
    const out = spec.target + spec.rewrite!("/barnamehsaz/api/v1/x");
    expect(out).toBe("http://backend:8000/api/v1/x");
    expect(out).not.toContain("/api/v1/api/v1");
  });
});
