<?php
declare(strict_types=1);
namespace App\Alert\DTO;

final class CreateAlertDTO
{
    public function __construct(
        public readonly string $name,
        public readonly string $metric,
        public readonly string $operator,
        public readonly float $threshold,
    ) {
    }

    /** @param array{name?: mixed, metric?: mixed, operator?: mixed, threshold?: mixed} $input */
    public static function fromArray(array $input): self
    {
        return new self(
            name: (string) ($input['name'] ?? ''),
            metric: (string) ($input['metric'] ?? ''),
            operator: (string) ($input['operator'] ?? ''),
            threshold: (float) ($input['threshold'] ?? 0),
        );
    }

    /** @return array{name: string, metric: string, operator: string, threshold: float} */
    public function toArray(): array
    {
        return [
            'name' => $this->name,
            'metric' => $this->metric,
            'operator' => $this->operator,
            'threshold' => $this->threshold,
        ];
    }
}
