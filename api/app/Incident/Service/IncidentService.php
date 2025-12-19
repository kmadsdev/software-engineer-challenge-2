<?php
declare(strict_types=1);
namespace App\Incident\Service;
use App\Incident\Repository\IncidentRepository;
use Hyperf\Di\Annotation\Inject;

class IncidentService {
    #[Inject]
    private IncidentRepository $repository;

    public function list(): array {
        return $this->repository->all();
    }

    public function find(int $id): ?array {
        return $this->repository->find($id);
    }

    /**
    * Register a new incident when an alert is triggered.
    * @param array{metric_name: string, app_name: string, value: float, alert_id: int} $payload
    */

    public function register(array $payload): array {
        $incident = $this->repository->create($payload);
        return $incident->toArray();
    }

    public function delete(int $id): bool {
        return $this->repository->delete($id);
    }
}
