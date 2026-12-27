
before("Reset Settings", () => {
  cy.resetSettings();
});

describe("Test Search, add to Watchlist and remove from Watchlist", () => {
  it("Should add to Watchlist and remove from Watchlist", () => {
    cy.login();
    cy.visit("/");

    cy.get("[data-testid=search]").type("The Matrix");
    cy.get("[data-testid=search]").type("{enter}");
    cy.get("[data-testid=search-results]").contains("The Matrix (1999)").click();
    cy.get("[data-testid=add-to-watchlist").click();

    expect(cy.contains("Add to watchlist").should("not.exist"));

    cy.visit("/en/watchlist")

    cy.get("[data-testid=watchlist]").should("exist");
    cy.get("[data-testid=search]").type("The Matrix");
    cy.get("[data-testid=search]").type("{enter}");
    expect(cy.get("[data-testid=watchlist]").contains("The Matrix (1999)").should("exist"));

    cy.get("[data-testid=remove-from-watchlist-tt0133093]").click();
    expect(cy.contains("The Matrix (1999)").should("not.exist"));
  });
});
