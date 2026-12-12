import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter, Routes, Route } from "react-router-dom";
import { AuthContext, type AuthContextValue } from "../src/lib/auth";
import { api } from "../src/lib/api";
import { CycleEditPage } from "../src/pages/CycleEditPage";
import { OfferingResourceSelection } from "../src/pages/OfferingResourceSelection";
import { SolverPage } from "../src/pages/Solver";

// Spy on the shared api client while keeping real ApiError / API_BASE etc.
vi.mock("../src/lib/api", async (importOriginal) => {
  const actual = await importOriginal<{ api: (...args: unknown[]) => Promise<unknown> }>();
  return { ...actual, api: vi.fn() };
});

const apiMock = vi.mocked(api);

function authValue(): AuthContextValue {
  return {
    accessToken: "tok",
    refreshToken: "ref",
    user: { id: 1, full_name: "Test" } as AuthContextValue["user"],
    ready: true,
    login: vi.fn(),
    logout: vi.fn(),
    changePassword: vi.fn(),
    mustChangePassword: false,
    role: "admin",
  };
}

// Mock api implementation based on path
function apiImpl(path: string, _opts?: unknown): Promise<unknown> {
  if (path.includes("/resources")) return Promise.resolve([]);
  if (path === "/phase2/planning-cycles") return Promise.resolve([
    { id: 5, name: "چرخهٔ ۵", term: "بهار", start_date: "2024-01-01T00:00:00.000Z" },
    { id: 6, name: "چرخهٔ ۶", term: "بهار", start_date: "2024-01-01T00:00:00.000Z" },
  ]);
  if (path.startsWith("/phase2/planning-cycles/")) return Promise.resolve({ id: 5, name: "چرخه", term: "بهار", start_date: "2024-01-01T00:00:00.000Z" });
  if (path.startsWith("/phase2/offerings/")) return Promise.resolve({ id: 7 });
  return Promise.resolve({});
}

describe("api unification regression", () => {
  beforeEach(() => {
    vi.spyOn(Storage.prototype, "getItem");
    apiMock.mockReset();
    apiMock.mockImplementation((path: string, _opts?: unknown) => apiImpl(path, _opts) as unknown as ReturnType<typeof api>);
  });

  it("CycleEditPage: update calls api with PUT /phase2/cycles/:id", async () => {
    render(
      <AuthContext.Provider value={authValue()}>
        <MemoryRouter initialEntries={["/cycles/5/edit"]}>
          <Routes>
            <Route path="/cycles/:cycleId/edit" element={<CycleEditPage />} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    await waitFor(() => expect(screen.getByRole("button", { name: "ذخیره تغییرات" })).not.toBeDisabled());
    fireEvent.click(screen.getByRole("button", { name: "ذخیره تغییرات" }));

    const calls = apiMock.mock.calls.filter((args) => args[0] === "/phase2/cycles/5");
    expect(calls.length).toBeGreaterThan(0);
    expect(calls[0][1]?.method).toBe("PUT");
    const getItemSpy = vi.spyOn(Storage.prototype, "getItem");
    expect(getItemSpy).not.toHaveBeenCalled();
  });

  it("CycleEditPage: archive confirms via ConfirmDialog then POST /phase2/cycles/:id/archive", async () => {
    render(
      <AuthContext.Provider value={authValue()}>
        <MemoryRouter initialEntries={["/cycles/5/edit"]}>
          <Routes>
            <Route path="/cycles/:cycleId/edit" element={<CycleEditPage />} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    await waitFor(() => expect(screen.getByRole("button", { name: "بایگانی چرخه" })).not.toBeDisabled());
    // No native confirm anymore: clicking the trigger opens the shared dialog.
    fireEvent.click(screen.getByRole("button", { name: "بایگانی چرخه" }));

    const confirmBtn = await screen.findByRole("button", { name: "بله، بایگانی شود" });
    fireEvent.click(confirmBtn);

    const archiveCalls = apiMock.mock.calls.filter((args) => args[0] === "/phase2/cycles/5/archive");
    expect(archiveCalls.length).toBeGreaterThan(0);
    expect(archiveCalls[0][1]?.method).toBe("POST");
    const getItemSpy = vi.spyOn(Storage.prototype, "getItem");
    expect(getItemSpy).not.toHaveBeenCalled();
  });

  it("CycleEditPage: archive ConfirmDialog closes on Escape without calling the API", async () => {
    render(
      <AuthContext.Provider value={authValue()}>
        <MemoryRouter initialEntries={["/cycles/5/edit"]}>
          <Routes>
            <Route path="/cycles/:cycleId/edit" element={<CycleEditPage />} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    await waitFor(() => expect(screen.getByRole("button", { name: "بایگانی چرخه" })).not.toBeDisabled());
    fireEvent.click(screen.getByRole("button", { name: "بایگانی چرخه" }));
    await screen.findByRole("button", { name: "بله، بایگانی شود" });

    fireEvent.keyDown(window, { key: "Escape" });
    await waitFor(() => expect(screen.queryByRole("button", { name: "بله، بایگانی شود" })).toBeNull());
    const archiveCalls = apiMock.mock.calls.filter((args) => args[0] === "/phase2/cycles/5/archive");
    expect(archiveCalls.length).toBe(0);
  });

  it("OfferingResourceSelection: save calls api with POST /phase2/offerings/:id/units/:uid/resources", async () => {
    render(
      <AuthContext.Provider value={authValue()}>
        <MemoryRouter initialEntries={["/offerings/7/units/9/resources"]}>
          <Routes>
            <Route path="/offerings/:offeringId/units/:unitId/resources" element={<OfferingResourceSelection />} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    await waitFor(() => expect(screen.getByRole("button", { name: "ذخیره" })).not.toBeDisabled());
    fireEvent.click(screen.getByRole("button", { name: "ذخیره" }));

    const saveCalls = apiMock.mock.calls.filter((args) => args[0].includes("/phase2/offerings/") && args[0].includes("/resources"));
    expect(saveCalls.length).toBeGreaterThan(0);
    expect(saveCalls[0][1]?.method).toBe("POST");
    const getItemSpy = vi.spyOn(Storage.prototype, "getItem");
    expect(getItemSpy).not.toHaveBeenCalled();
  });

  it("SolverPage: preselects the cycle from the ?cycle= query param", async () => {
    render(
      <AuthContext.Provider value={authValue()}>
        <MemoryRouter initialEntries={["/solve?cycle=5"]}>
          <Routes>
            <Route path="/solve" element={<SolverPage />} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    // The cycle list loads, then the ?cycle= param preselects id 5.
    await screen.findByText("چرخهٔ ۵");
    await waitFor(() => {
      const sel = screen.getAllByRole("combobox")[0] as HTMLSelectElement;
      const selected = Array.from(sel.options).find((o) => o.selected);
      expect(selected?.value).toBe("5");
    });
  });
});
