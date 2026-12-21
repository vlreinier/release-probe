import { defineModuleManifest } from "@terpjs/contract";

import { Home } from "./Home";

const APP_TITLE = "Release Probe";

// The landing module ("/" belongs to it) — auto-discovered like every module slot.
export const manifest = defineModuleManifest({
  name: "home",
  routes: [{ path: "/", view: "Home" }],
  nav: [{
label: APP_TITLE,
    to: "/",
    icon: "home",
  }],
});

export const views = { Home };
