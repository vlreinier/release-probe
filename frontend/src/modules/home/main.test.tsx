import { render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import i18n from "../../../i18n.json";
import layout from "../../../layout-contract.json";
import { Home } from "./Home";
import { manifest, views } from "./module";
import { defineAppLocales, LOCALE_EN, LOCALE_NL, renderTerpApp } from "@terpjs/react-core";

const APP_TITLE = "Release Probe";

vi.mock("@terpjs/react-core", async (original) => ({
  ...await original<typeof import("@terpjs/react-core")>(),
  renderTerpApp: vi.fn(),
  defineAppLocales: vi.fn(() => ["registered"]),
}));

test("the published shell has one home module with no developer credentials", async () => {
  vi.stubEnv("DEV", false);
  try {
    await import("./main");
    expect(defineAppLocales).toHaveBeenCalledWith(i18n, { en: LOCALE_EN, nl: LOCALE_NL });
    expect(renderTerpApp).toHaveBeenCalledWith({
      title: APP_TITLE,
      layout,
      modules: { "./modules/home/module.tsx": expect.objectContaining({ manifest, views }) },
      locales: ["registered"],
      sourceLocale: i18n.sourceLocale,
      devCredentials: undefined,
    });
  } finally {
    vi.unstubAllEnvs();
  }
});

test("the app navigation opens the expected landing page", () => {
  expect(manifest).toMatchObject({
    name: "home",
    routes: [{ path: "/", view: "Home" }],
    nav: [{ label: APP_TITLE, to: "/", icon: "home" }],
  });
  expect(views.Home).toBe(Home);
  render(<Home />);
  expect(screen.getByText("Release Probe")).toBeVisible();
  expect(screen.getByText("uv run terp new module <name>")).toBeVisible();
  expect(document.body).toHaveTextContent(" uv run terp new module <name> ");
  expect(screen.getByText(/Je app draait|Your app is running/)).toBeVisible();
});

test("the workbench can supply the seeded development account", async () => {
  vi.resetModules();
  vi.stubEnv("DEV", true);
  try {
    await import("./main");
    expect(renderTerpApp).toHaveBeenLastCalledWith(expect.objectContaining({
      devCredentials: { email: "admin@example.test", password: "correct horse battery staple" },
    }));
  } finally {
    vi.unstubAllEnvs();
  }
});
