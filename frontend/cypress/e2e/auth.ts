before("Reset Settings", () => {
  cy.resetSettings();
});

describe("Test Login", () => {
  it("Should Login", () => {
    cy.login();
  });
});

describe("Test logout", () => {
  it("Should logout", () => {
    cy.login();

    cy.contains("Logout").click();

    expect(cy.get("#welcome").should("exist"));
    expect(cy.contains("Logout").should("not.exist"));
  });
});
