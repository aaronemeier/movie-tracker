// ***********************************************
// This example namespace declaration will help
// with Intellisense and code completion in your
// IDE or Text Editor.
// ***********************************************
// NOTE: You can use it like so:
// Cypress.Commands.add('customCommand', customCommand);
//
// ***********************************************
// This example commands.js shows you how to
// create various custom commands and overwrite
// existing commands.
//
// For more comprehensive examples of custom
// commands please read more here:
// https://on.cypress.io/custom-commands
// ***********************************************

function resetSettings(): void {
  cy.exec("npm run e2e:reset_settings", {
    log: true,
    env: {
      E2E_BACKEND_URL: Cypress.env("backendUrl"),
      E2E_USERNAME: Cypress.env("username"),
      E2E_PASSWORD: Cypress.env("password")
    }
  });
}

function login(): void {
  cy.visit("/login");
  cy.get("[data-testid=login-email]").clear().type(Cypress.env("username"));
  cy.get("[data-testid=login-password]").clear().type(Cypress.env("password"));
  cy.get("button[type=submit]").click();

  expect(cy.contains("Logout").should("exist"));
}

Cypress.Commands.add("resetSettings", resetSettings);
Cypress.Commands.add("login", login);
