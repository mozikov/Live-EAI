#! /usr/bin/env bash

# Create initial data in DB
if [ "$1" == "--seed" ]; then
    python -m app.seeders --seed
else
    python -m app.seeders
fi