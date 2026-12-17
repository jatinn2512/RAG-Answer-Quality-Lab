# Keeping unmatched rows in a report

## Filter the match

A LEFT JOIN retains each left-side row even when the join finds no match. Put conditions that define an acceptable right-side match in ON. A WHERE predicate on a right-side value can discard the null-extended row after the join and silently remove customers with no qualifying orders.

## Count shipped orders per customer

Join customers c to orders o with `ON o.customer_id = c.id AND o.state = 'shipped'`. Group by c.id and use `count(o.id)` for the order count, assuming o.id is a non-null primary key. For a customer with no shipments this yields zero. Using count(*) would count the retained customer row and yield one.

## References

[Technical reference](https://www.postgresql.org/docs/current/queries-table-expressions.html)
