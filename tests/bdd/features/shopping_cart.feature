Feature: Shopping Cart, Promo Codes, and Checkout
  As a registered ShopCart customer
  I want to add products, validate stock, apply promo codes, and complete checkout
  So that I pay the accurate total including shipping and regional tax

  Background:
    Given a signed-in ShopCart customer

  Scenario: Add an in-stock item and complete checkout with a valid promo code
    When the customer adds 1 unit of product 1 to the cart
    And the customer checks out with promo code "SAVE10" in region "EU"
    Then the order is confirmed with subtotal 89.99 and discount 9.00
    And the order shipping is 0.00 and total is 97.19
    And product 1 stock decreases to 11

  Scenario: Block adding a product that is out of stock
    When the customer tries to add 1 unit of out-of-stock product 7
    Then the cart operation fails with "out of stock"

  Scenario: Reject an expired promo code during checkout
    When the customer adds 1 unit of product 2 to the cart
    And the customer tries to checkout with promo code "EXPIRED20" in region "EU"
    Then the checkout fails with "expired"

  Scenario Outline: Apply regional tax and shipping threshold at checkout
    When the customer adds <qty> unit of product 4 to the cart
    And the customer checks out without a promo code in region "<region>"
    Then the order shipping is <shipping> and tax is <tax>

    Examples:
      | qty | region | shipping | tax  |
      | 1   | US     | 5.99     | 3.36 |
      | 2   | EU     | 0.00     | 16.80 |
