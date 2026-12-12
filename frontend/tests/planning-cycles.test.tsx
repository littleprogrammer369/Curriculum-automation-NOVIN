import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter, Routes, Route } from "react-router-dom";
import { AuthContext, type AuthContextValue } from "../src/lib/auth";
import { api } from "../src/lib/api";
import { PlanningCycles } from "../src/pages/PlanningCycles";

vi.mock("../src/lib/api", async (importOriginal) => {
  const actual = await importOriginal<{ api: (...args: unknown[]) => Promise<unknown> }>();
  return { ...actual, api: vi.fn() };
});

const apiMock = vi.mocked(api);

function authValue(role: "admin" | "unit_manager" = "admin"): AuthContextValue {
  return {
    accessToken: "tok",
    refreshToken: "ref",
    user: { id: 1, full_name: "Test" } as AuthContextValue["user"],
    ready: true,
    login: vi.fn(),
    logout: vi.fn(),
    changePassword: vi.fn(),
    mustChangePassword: false,
    role,
  };
}

function apiImpl(path: string, _opts?: unknown): Promise<unknown> {
  if (path === "/phase2/planning-cycles") {
    return Promise.resolve([
      { id: 1, name: "چرخهٔ ۱", term: "بهار", status: "open", start_date: null, end_date: null, created_at: "x", deleted_at: null },
    ]);
  }
  return Promise.resolve({});
}

function deleteCalls() {
  return apiMock.mock.calls.filter(
    (c) => c[0] === "/phase2/planning-cycles/1" && ((c[1] ?? {}) as { method?: string }).method === "DELETE",
  );
}

function renderPage(role: "admin" | "unit_manager" = "admin") {
  return render(
    <AuthContext.Provider value={authValue(role)}>
      <MemoryRouter initialEntries={["/cycles"]}>
        <Routes>
          <Route path="/cycles" element={<PlanningCycles />} />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>
  );
}

describe("PlanningCycles archive via ConfirmDialog", () => {
  beforeEach(() => {
    apiMock.mockReset();
    apiMock.mockImplementation((path: string, opts?: unknown) => apiImpl(path, opts) as unknown as ReturnType<typeof api>);
  });

  it("admin: بایگانی opens the dialog and sends no DELETE until confirmed", async () => {
    renderPage("admin");
    const trigger = await screen.findByRole("button", { name: "بایگانی" });
    expect(trigger).not.toBeDisabled();

    fireEvent.click(trigger);
    await screen.findByRole("button", { name: "بله، بایگانی شود" });
    expect(deleteCalls().length).toBe(0);
  });

  it("cancel / Escape makes no DELETE call", async () => {
    renderPage("admin");
    await screen.findByRole("button", { name: "بایگانی" });
    fireEvent.click(screen.getByRole("button", { name: "بایگانی" }));
    await screen.findByRole("button", { name: "بله، بایگانی شود" });

    fireEvent.keyDown(window, { key: "Escape" });
    await waitFor(() => expect(screen.queryByRole("button", { name: "بله، بایگانی شود" })).toBeNull());
    expect(deleteCalls().length).toBe(0);
  });

  it("confirming sends DELETE exactly once", async () => {
    renderPage("admin");
    await screen.findByRole("button", { name: "بایگانی" });
    fireEvent.click(screen.getByRole("button", { name: "بایگانی" }));
    const confirmBtn = await screen.findByRole("button", { name: "بله، بایگانی شود" });

    fireEvent.click(confirmBtn);
    await waitFor(() => expect(deleteCalls().length).toBe(1));
    // exactly one: no duplicate request from a second click on the disabled button
    expect(deleteCalls().length).toBe(1);
  });

  it("unit_manager: the بایگانی trigger is not rendered", async () => {
    renderPage("unit_manager");
    await screen.findByText("چرخهٔ ۱"); // list loaded, table rendered
    expect(screen.queryByRole("button", { name: "بایگانی" })).toBeNull();
    expect(deleteCalls().length).toBe(0);
  });
});