<?php

declare(strict_types=1);

namespace App\Alert\Service;

use App\Alert\Repository\AlertRepository;
use Hyperf\Di\Annotation\Inject;

class AlertService {
    #[Inject]
    private AlertRepository $repository;

    public function list(): array {
        return $this->repository->all();
    }

    public function find(int $id): ?array {
        return $this->repository->find($id);
    }

    public function create(array $data): array {
        $alert = $this->repository->create($data);
        return $alert->toArray();
    }

    public function update(int $id, array $data): ?array {
        $alert = $this->repository->update($id, $data);
        return $alert?->toArray();
    }

    public function delete(int $id): bool {
        return $this->repository->delete($id);
    }

    public function enable(int $id): ?array {
        return $this->repository->setEnabled($id, true)?->toArray();
    }

    public function disable(int $id): ?array {
        return $this->repository->setEnabled($id, false)?->toArray();
    }

    public function getEnabledAlerts(): array {
        return $this->repository->allEnabled();
    }

    /**
    * Evaluate a metric value against enabled alerts and return trigg
    * @return int[] IDs of triggered alerts
    */
    
    public function evaluate(string $metricName, float $value): array {
        $enabledAlerts = $this->repository->allEnabledForMetric($metricName);
        $triggered = [];

        foreach ($enabledAlerts as $alert) {
            if ($this->meetsCondition($value, $alert['operator'], (float) $alert['threshold'])) {
                $triggered[] = (int) $alert['id'];
            }
        }

        return $triggered;
    }

    private function meetsCondition(float $value, string $operator, float $threshold): bool {
        return match ($operator) {
            '>' => $value > $threshold,
            '>=' => $value >= $threshold,
            '<' => $value < $threshold,
            '<=' => $value <= $threshold,
            '=', '==' => abs($value - $threshold) < 0.0001,
            '!=' => abs($value - $threshold) >= 0.0001,
            default => false,
        };
    }
}
