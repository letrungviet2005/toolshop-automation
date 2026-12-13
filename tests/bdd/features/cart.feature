Feature: Search and add products to the shopping cart
  As a shopper
  I want to find a tool and choose its quantity
  So that the cart shows the correct items and amount to pay

  Background:
    Given I am on the home page with an empty cart

  Scenario Outline: A searched product is added with the correct quantity and price
    When I search for "<keyword>"
    And I open the product "<product>"
    And I add the product with quantity <quantity>
    And I view the cart
    Then the cart contains "<product>" with quantity <quantity>
    And its line price equals the unit price times <quantity>
    And the cart total equals the sum of its line prices

    Examples:
      | keyword | product            | quantity |
      | pliers  | Combination Pliers | 1        |
      | hammer  | Claw Hammer        | 3        |
