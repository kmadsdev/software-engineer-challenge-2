<?php
declare(strict_types=1);
namespace App\Incident\Repository;
use App\Incident\Model\Incident;

class IncidentRepository {
    public function create(array $data): Incident {
        return Incident::query()->create($data);
    }
}
