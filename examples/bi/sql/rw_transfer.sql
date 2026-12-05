UPDATE accounts SET bal_cents = bal_cents - :{amt:long} WHERE id = :{a:int};
UPDATE accounts SET bal_cents = bal_cents + :{amt:long} WHERE id = :{b:int}
