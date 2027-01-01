# The steps in Baserow 3.0.3, started as its makers say: https://github.com/baserow/baserow/blob/3.0.3/docs/installation/install-with-docker.md
RESTLESS=1 # the server never stops working

server() {
  box baserow baserow -e BASEROW_PUBLIC_URL=http://localhost -v baserow_data:/baserow/data
  answers 900 http://localhost/api/_health/
}
inside() { # inside offered: what stands in Baserow's own database, as out/offered/baserow-inside.csv. Its export changes some values, so we look behind it
  local table columns; table=$(ask "select max(table_id) from database_field where name = 'Ticket' and not trashed")
  columns=$(ask "select string_agg(format('field_%s as %I', id, name), ', ' order by id) from database_field where table_id = $table and not trashed")
  ask "copy (select $columns from database_table_$table where not trashed order by \"order\", id) to stdout with csv header" > ~/work/out/"$1"/baserow-inside.csv
}
ask() { podman exec -u postgres baserow psql baserow -Atc "$1"; }
