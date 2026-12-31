"""Offline database exercise. sqlite3 in memory ONLY; not a PostgreSQL simulation."""
import sqlite3

def check():
    checks = 0
    def expect(condition):
        nonlocal checks
        assert condition
        checks += 1

    # Lab 1: connection budget arithmetic, not real pool implementation.
    limit, reserve, other, per = 100, 15, 10, 7
    budget = limit - reserve - other
    expect(budget == 75)
    expect(10 * per <= budget)
    expect(12 * per > budget)  # rolling surge
    expect(budget // 20 == 3)

    # Lab 2: a deterministic SQLite-only selective query and index plan.
    db = sqlite3.connect(":memory:")
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("CREATE TABLE customers(id INTEGER PRIMARY KEY)")
        db.execute("INSERT INTO customers VALUES (1), (2)")
        db.execute("CREATE TABLE quotes(id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id), amount INTEGER NOT NULL)")
        db.executemany("INSERT INTO quotes VALUES (?, ?, ?)", [(i, 1, 100+i) for i in range(1, 101)])
        before = db.execute("EXPLAIN QUERY PLAN SELECT amount FROM quotes WHERE customer_id = 2").fetchall()
        expect(any("SCAN" in row[3].upper() for row in before))
        db.execute("CREATE INDEX idx_customer ON quotes(customer_id)")
        after = db.execute("EXPLAIN QUERY PLAN SELECT amount FROM quotes WHERE customer_id = 2").fetchall()
        expect(any("IDX_CUSTOMER" in row[3].upper() for row in after))
        expect(db.execute("SELECT count(*) FROM quotes WHERE customer_id=1").fetchone()[0] == 100)
        db.commit()

        # Lab 3: rollback and declared referential integrity.
        db.execute("UPDATE quotes SET amount=999 WHERE id=1")
        expect(db.execute("SELECT amount FROM quotes WHERE id=1").fetchone()[0] == 999)
        db.rollback()
        expect(db.execute("SELECT amount FROM quotes WHERE id=1").fetchone()[0] == 101)
        try:
            db.execute("INSERT INTO quotes VALUES (101, 999, 1)")
        except sqlite3.IntegrityError:
            db.rollback()
            expect(True)
        else:
            raise AssertionError("foreign key should fail")

        # Lab 4: demonstrate compatible expansion; explicitly projected old query.
        db.execute("ALTER TABLE quotes ADD COLUMN currency TEXT")
        expect(db.execute("SELECT id, amount FROM quotes WHERE id=1").fetchone() == (1, 101))
        expect(db.execute("SELECT currency FROM quotes WHERE id=1").fetchone()[0] is None)
        db.execute("UPDATE quotes SET currency='INR' WHERE currency IS NULL")
        expect(db.execute("SELECT currency FROM quotes WHERE id=1").fetchone()[0]=="INR")
        expect(db.execute("SELECT count(*) FROM quotes WHERE currency IS NULL").fetchone()[0] == 0)
        db.commit()
    finally:
        db.close()

    print(f"PASS: {checks} offline assertions across four labs")
if __name__ == "__main__":
    check()
