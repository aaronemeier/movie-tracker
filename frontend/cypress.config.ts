import { defineConfig } from "cypress";

export default defineConfig({
  supportFolder: "cypress/support",
  fixturesFolder: "cypress/fixtures",
  videosFolder: "cypress/videos",
  video: true,
  screenshotsFolder: "cypress/screenshots",
  chromeWebSecurity: false,
  e2e: {
    setupNodeEvents(on, config) {
      config.env["username"] = process.env["E2E_USERNAME"] || "admin@example.com";
      config.env["password"] = process.env["E2E_PASSWORD"] || "password";
      config.env["backendUrl"] = process.env["E2E_BACKEND_URL"] || "http://localhost:8000";
      return config;
    },
    baseUrl: "http://localhost:3000",
    supportFile: "cypress/support/e2e.ts",
    experimentalRunAllSpecs: true
  },
  reporter: "junit",
  reporterOptions: {
    mochaFile: "report.xml",
    toConsole: true
  },
  experimentalStudio: true,
});
