before("Reset Settings", () => {
  cy.resetSettings();
});

describe("Test user settings", () => {
  it("Should Login", () => {
    cy.login();
    cy.visit("/settings/profile");

    cy.get("[data-testid=calendar-enabled]").check();
    cy.get("[data-testid=notifications-enabled]").check();
    cy.get("[data-testid=daily-notifications-enabled]").check();
    cy.get('button[type="submit"]').click();

    expect(cy.contains("Successfully updated your profile.").should("exist"));
  });
});

