import { describe, it, expect } from "vitest";
import { buildApiProxy, API_PROXY_PREFIX } from "../vite.proxy";

describe("Vite preview proxy rewrite (Phase 10.2 hotfix)", () => {
  it("strips the SPA mount prefix and forwards to the bare backend origin", () => {
    const proxy = buildApiProxy("http://backend:8000");
    expect(API_PROXY_PREFIX).toBe("/barnamehsaz/api");
    const spec = proxy[API_PROXY_PREFIX];
    expect(spec).toBeDefined();
    // target is the BARE origin — the /api/v1 prefix must NOT be repeated in it
    expect(spec.target).toBe("http://backend:8000");
    expect(spec.target).not.toContain("/api/v1");
    // rewrite strips /barnamehsaz, leaving /api/v1/... on the request
    expect(spec.pathRewrite("/barnamehsaz/api/v1/health")).toBe("/api/v1/health");
    expect(spec.pathRewrite("/barnamehsaz/api/v1/phase2/cycles/7")).toBe("/api/v1/phase2/cycles/7");
    // end-to-end path that reaches the backend
    const out = spec.target + spec.pathRewrite("/barnamehsaz/api/v1/health");
    expect(out).toBe("http://backend:8000/api/v1/health");
  });

  it("never doubles the /api/v1 prefix (request + target)", () => {
    const proxy = buildApiProxy("http://backend:8000");
    const spec = proxy[API_PROXY_PREFIX];
    const out = spec.target + spec.pathRewrite("/barnamehsaz/api/v1/x");
    expect(out).toBe("http://backend:8000/api/v1/x");
    expect(out).not.toContain("/api/v1/api/v1");
  });
});
