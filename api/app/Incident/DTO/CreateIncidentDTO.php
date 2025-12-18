<?php
declare(strict_types=1);
namespace App\Incident\DTO;

final class CreateIncidentDTO
{
    public function __construct(
        public readonly string $metricName,
        public readonly string $appName,
        public readonly float $value,
    ) {
    }

    /** @param array{metricName?: mixed, appName?: mixed, value?: mixed} $input */
    public static function fromArray(array $input): self
    {
        return new self(
            metricName: (string) ($input['metricName'] ?? ''),
            appName: (string) ($input['appName'] ?? ''),
            value: (float) ($input['value'] ?? 0),
        );
    }

    /** @return array{metric_name: string, app_name: string, value: float} */
    public function toArray(): array
    {
        return [
            'metric_name' => $this->metricName,
            'app_name' => $this->appName,
            'value' => $this->value,
        ];
    }
}
