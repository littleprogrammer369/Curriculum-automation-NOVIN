import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Routes, Route } from "react-router-dom";
import { AuthContext, type AuthContextValue } from "../src/lib/auth";
import { Landing } from "../src/pages/Landing";

function authValue(over: Partial<AuthContextValue> = {}): AuthContextValue {
  return {
    accessToken: null,
    refreshToken: null,
    user: null,
    ready: true,
    login: vi.fn(),
    logout: vi.fn(),
    changePassword: vi.fn(),
    mustChangePassword: false,
    role: null,
    ...over,
  };
}

function landingUi(dashMarker = "داشبورد-هدف") {
  return (
    <MemoryRouter initialEntries={["/"]}>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/dashboard" element={<div>{dashMarker}</div>} />
      </Routes>
    </MemoryRouter>
  );
}

describe("Landing", () => {
  it("redirects logged-in users to the dashboard instead of a blank page", () => {
    render(
      <AuthContext.Provider value={authValue({ accessToken: "tok", role: "admin" })}>
        {landingUi()}
      </AuthContext.Provider>,
    );
    expect(screen.getByText("داشبورد-هدف")).toBeInTheDocument();
  });

  it("shows the Persian hero and the login CTA for anonymous users", () => {
    render(<AuthContext.Provider value={authValue()}>{landingUi()}</AuthContext.Provider>);
    expect(screen.getByText("هماهنگی واحد‌ها، بدون تداخل.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "ورود به سامانه" })).toBeInTheDocument();
  });

  it("shows a loading state (never a blank page) while auth settles", () => {
    render(
      <AuthContext.Provider value={authValue({ ready: false })}>
        {landingUi()}
      </AuthContext.Provider>,
    );
    expect(screen.getByRole("status")).toBeInTheDocument();
  });
});
