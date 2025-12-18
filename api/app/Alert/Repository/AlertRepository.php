<?php
declare(strict_types=1);
namespace App\Alert\Repository;
use App\Alert\Model\Alert;

class AlertRepository {
    public function allEnabled(): array {
        return Alert::query()
            ->where('enabled', true)
            ->get()
            ->toArray();
    }

    public function create(array $data): Alert {
        return Alert::query()->create($data);
    }
}
