ENV_FILE=.env

build-landing-builder:
	@echo "=========================================================================="
	@echo "=================== EXECUTING ACTION FOR LANDING_BUILDER ====================="
	@echo "=========================================================================="
	@docker compose --env-file $(ENV_FILE) -f docker-compose-provision.yaml build --no-cache --progress=plain landing-builder;
	@echo "[SUCCESS] Build completed successfully.";

upd:
	docker compose --env-file $(ENV_FILE) -f docker-compose.yaml up -d
up:
	docker compose --env-file $(ENV_FILE) -f docker-compose.yaml up
down:
	docker compose  --env-file $(ENV_FILE) -f docker-compose.yaml down --remove-orphans
restart: down upd
