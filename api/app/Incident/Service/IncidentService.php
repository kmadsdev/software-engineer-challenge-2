<?php
declare(strict_types=1);
namespace App\Incident\Service;

class IncidentService {
    public function register(array $payload): array {
        return [
            'incident_id' => 1,
            'created_at' => date('c'),
        ];
    }
}
