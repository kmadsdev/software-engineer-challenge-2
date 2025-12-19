<?php
declare(strict_types=1);
namespace App\Alert\Repository;
use App\Alert\Model\Alert;

class AlertRepository {
    public function all(): array {
        return Alert::query()->orderBy('id', 'desc')->get()->toArray();
    }

    public function find(int $id): ?array {
        $alert = Alert::query()->find($id);
        return $alert?->toArray();
    }

    public function create(array $data): Alert {
        return Alert::query()->create($data);
    }

    public function update(int $id, array $data): ?Alert {
        $alert = Alert::query()->find($id);
        if (! $alert) {
            return null;
        }
        $alert->update($data);
        return $alert->fresh();
    }

    public function delete(int $id): bool {
        return (bool) Alert::query()->where('id', $id)->delete();
    }

    public function setEnabled(int $id, bool $enabled): ?Alert {
        $alert = Alert::query()->find($id);
        if (! $alert) {
            return null;
        }
        $alert->enabled = $enabled;
        $alert->save();
        return $alert;
    }

    public function allEnabled(): array {
        return Alert::query()
            ->where('enabled', true)
            ->get()
            ->toArray();
    }

    public function allEnabledForMetric(string $metricName): array {
        return Alert::query()
            ->where('enabled', true)
            ->where('metric', $metricName)
            ->get()
            ->toArray();
    }
}
