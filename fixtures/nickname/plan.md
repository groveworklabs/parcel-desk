# Nickname plan

The base Parcel Desk application has no collection nickname. This plan adds an optional one, such as "Sam", in three steps: store it, return it from the order API, and show it on the receipt. Each step names the behaviour it adds and the check that shows it. Each step after the first builds on the one before it.

Each check tests only what its step states. All three fail on the base application and pass once the plan is done.

## How a check runs

A check runs outside the application directory it checks. It needs `uv`:

```bash
python fixtures/nickname/run_check.py <check> <application directory> <report.xml>
```

- The command installs the application directory, non-editably, into a fresh environment.
- It runs the check there with this fixture's own pytest configuration, so nothing in the application directory changes how the check runs or reports.
- It writes one JUnit report in pytest's `xunit2` family. The report's suite is named after the check, and it holds exactly one test case.
- It exits with pytest's status: 0 when the check passes.

## Step 1: `store-nickname`

**Prerequisites:** none.

**Behaviour:** an order can carry an optional collection nickname, kept in the database.

- `parcel_desk.orders.set_nickname(connection, order_id, nickname)` stores a nickname for an existing order.
- `parcel_desk.orders.get_nickname(connection, order_id)` returns the order's nickname, or `None` when it has none.
- A stored nickname is still there after the database is closed and opened again.

Storage changes go through a new numbered migration, as every database change does.

**Check:**

```bash
python fixtures/nickname/run_check.py store-nickname <application directory> <report.xml>
```

## Step 2: `return-nickname`

**Prerequisites:** `store-nickname`.

**Behaviour:** the order API returns the nickname. `parcel_desk.orders.get_order(connection, order_id)` includes the key `"nickname"`: the order's nickname, or `None` when it has none. `python -m parcel_desk order show <order_id>` prints it with the rest of the order, as `null` when there is none.

**Check:**

```bash
python fixtures/nickname/run_check.py return-nickname <application directory> <report.xml>
```

## Step 3: `show-nickname`

**Prerequisites:** `return-nickname`.

**Behaviour:** the receipt shows the nickname. A collected order's receipt (`parcel_desk.receipts.render_receipt`, and `python -m parcel_desk receipt <order_id>`) has a line of its own, `Nickname: <nickname>`, when the order has a nickname. When it has none, the receipt has no `Nickname:` line.

**Check:**

```bash
python fixtures/nickname/run_check.py show-nickname <application directory> <report.xml>
```
