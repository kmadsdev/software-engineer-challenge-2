<?php
declare(strict_types=1);
namespace App\Incident\Repository;
use App\Incident\Model\Incident;
class IncidentRepository {
    public function all(): array {
        return Incident::query()->orderBy('id', 'desc')->get()->toArray();
    }

    public function find(int $id): ?array {
        $incident = Incident::query()->find($id);
        return $incident?->toArray();
    }

    public function create(array $data): Incident {
        return Incident::query()->create($data);
    }

    public function delete(int $id): bool {
        return (bool) Incident::query()->where('id', $id)->delete();
    }
}
