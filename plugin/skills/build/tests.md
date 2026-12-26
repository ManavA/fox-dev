# Good and bad tests

## Good: behaviour through the interface

```typescript
test("user can check out with a valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

It uses only the public API, describes what (not how), survives internal refactors, and makes one logical assertion.

## Bad: implementation-coupled

```typescript
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

Red flags: mocking internal collaborators, testing private methods, asserting call counts or order, checking a result by querying the database instead of the interface, a name that says how, a test that breaks on a refactor with no behaviour change.

## Bad: tautological

```typescript
// Recomputes the expected value the way the code does: passes by construction
const expected = items.reduce((sum, i) => sum + i.price, 0);
expect(calculateTotal(items)).toBe(expected);

// Independent literal
expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
```

## Shape

Name the behaviour (`rejects_expired_token`, not `test_auth_2`), and prefer readable repetition over shared helpers that hide what is being tested.
