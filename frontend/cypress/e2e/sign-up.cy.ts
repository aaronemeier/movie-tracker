import { faker } from "@faker-js/faker";


describe("Test Sign Up", () => {
  it("Should Sign Up", () => {

    const email = `${faker.person.firstName()}.${faker.person.lastName()}${faker.number.int()}@example.com`;
    cy.fixture("createUserResponse").then((createUserResponse) => {
      createUserResponse.email = email;
      cy.intercept("POST", "/users/", createUserResponse);
    });

    cy.visit("/sign-up");

    cy.get("[data-testid=signup-email]").type(email);
    cy.get("[data-testid=signup-password]").type("aipu9sSAdghpasbd!");
    cy.get("button[type=submit]").click();

    expect(cy.contains(`An email for activation has been sent to ${email}. Please check your inbox`).should("exist"));
  });
});
