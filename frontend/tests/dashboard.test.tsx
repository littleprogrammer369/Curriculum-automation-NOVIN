import { describe, it, expect, vi, beforeAll } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { AuthContext, type AuthContextValue } from "../src/lib/auth";
import { Dashboard } from "../src/pages/Dashboard";

function authValue(role: "admin" | "unit_manager"): AuthContextValue {
  return {
    accessToken: "tok",
    refreshToken: null,
    user: null,
    ready: true,
    login: vi.fn(),
    logout: vi.fn(),
    changePassword: vi.fn(),
    mustChangePassword: false,
    role,
  };
}

function renderDash(role: "admin" | "unit_manager") {
  return render(
    <AuthContext.Provider value={authValue(role)}>
      <MemoryRouter initialEntries={["/dashboard"]}>
        <Dashboard />
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

// Dashboard fetches lists through the typed client; stub the global fetch so
// the query layer deterministically enters its error state in jsdom.
beforeAll(() => {
  globalThis.fetch = vi.fn(() => Promise.reject(new Error("no network in unit tests"))) as unknown as typeof fetch;
});

describe("Dashboard CTA (role-aware)", () => {
  it("admin sees the create-cycle CTA", () => {
    renderDash("admin");
    expect(screen.getByRole("link", { name: "ایجاد چرخه" })).toBeInTheDocument();
  });

  it("unit manager only sees the view-cycles CTA (create stays admin-only)", () => {
    renderDash("unit_manager");
    expect(screen.getByRole("link", { name: "مشاهدهٔ چرخه‌ها" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "ایجاد چرخه" })).not.toBeInTheDocument();
  });
});
