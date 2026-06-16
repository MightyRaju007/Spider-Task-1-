#!/bin/sh

until pg_isready -h database -p 5432; do
	echo "waiting for PostgreSQL to startup"
	sleep 1
done

echo "PostgreSQL is ready"
exec ./server
