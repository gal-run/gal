terraform {
  # Partial backend configuration: the connection string comes from PG_CONN_STR in the environment of the run, together
  # with the password and CA, so no private address or credential is written in this public repository.
  backend "pg" {}
}
