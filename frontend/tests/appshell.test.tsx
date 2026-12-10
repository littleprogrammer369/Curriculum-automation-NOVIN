import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { AuthContext, type AuthContextValue } from "../src/lib/auth";
import { AppShell } from "../src/layouts/AppShell";

function authValue(): AuthContextValue {
  return {
    accessToken: "tok",
    refreshToken: null,
    user: null,
    ready: true,
    login: vi.fn(),
    logout: vi.fn(),
    changePassword: vi.fn(),
    mustChangePassword: false,
    role: "admin",
  };
}

function renderShell() {
  return render(
    <AuthContext.Provider value={authValue()}>
      <MemoryRouter initialEntries={["/dashboard"]}>
        <AppShell title="داشبورد">
          <div>صفحهٔ اصلی</div>
        </AppShell>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

const menuBtn = () => screen.getByRole("button", { name: /منو/ });

describe("AppShell mobile menu (interactive)", () => {
  it("is closed initially: no backdrop, aria-expanded=false", () => {
    const c = renderShell();
    const btn = menuBtn();
    expect(btn).toHaveAttribute("aria-expanded", "false");
    expect(c.container.querySelector(".shell-backdrop")).toBeNull();
    expect(c.container.querySelector(".shell-nav")).not.toHaveClass("is-open");
  });

  it("opens with the toggle button and closes with Escape", () => {
    const c = renderShell();
    fireEvent.click(menuBtn());
    expect(menuBtn()).toHaveAttribute("aria-expanded", "true");
    expect(c.container.querySelector(".shell-nav")).toHaveClass("is-open");
    expect(c.container.querySelector(".shell-backdrop")).not.toBeNull();
    fireEvent.keyDown(window, { key: "Escape" });
    expect(menuBtn()).toHaveAttribute("aria-expanded", "false");
    expect(c.container.querySelector(".shell-backdrop")).toBeNull();
  });

  it("closes when the backdrop is clicked", () => {
    const c = renderShell();
    fireEvent.click(menuBtn());
    const backdrop = c.container.querySelector(".shell-backdrop")!;
    expect(backdrop).not.toBeNull();
    fireEvent.click(backdrop);
    expect(menuBtn()).toHaveAttribute("aria-expanded", "false");
    expect(c.container.querySelector(".shell-backdrop")).toBeNull();
  });

  it("closes after a nav route is chosen", () => {
    const c = renderShell();
    fireEvent.click(menuBtn());
    expect(c.container.querySelector(".shell-nav")).toHaveClass("is-open");
    fireEvent.click(screen.getByText("چرخه‌های برنامه‌ریزی"));
    expect(c.container.querySelector(".shell-nav")).not.toHaveClass("is-open");
    expect(c.container.querySelector(".shell-backdrop")).toBeNull();
  });
});
