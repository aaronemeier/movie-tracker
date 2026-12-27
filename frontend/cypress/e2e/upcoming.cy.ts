before("Reset Settings", () => {
  cy.resetSettings();
});

describe("Test upcoming media", () => {
  it("Visits Home", () => {
    cy.visit("/en/");
    cy.get("[data-testid=welcome]").should("exist");
    cy.contains("Track upcoming movies or TV shows by email or calendar notifications.");
  });
});
