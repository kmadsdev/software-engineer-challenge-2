<?php
declare(strict_types=1);
namespace App\Alert\Service;

class AlertService {
    public function list(): array {
        return [];
    }

    public function create(array $data): array {
        return [
            'id' => 1,
            'status' => 'created',
        ];
    }
}
