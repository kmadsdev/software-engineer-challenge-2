<?php

declare(strict_types=1);

namespace App\Alert\DTO;

final class UpdateAlertDTO {
    public function __construct(
        public readonly ?string $name = null,
        public readonly ?string $metric = null,
        public readonly ?string $operator = null,
        public readonly ?float $threshold = null,
        public readonly ?bool $enabled = null,
    ) {
    }

    /** @param array<string, mixed> $input */
    public static function fromArray(array $input): self {
        return new self(
            name: isset($input['name']) ? (string) $input['name'] : null,
            metric: isset($input['metric']) ? (string) $input['metric'] : null,
            operator: isset($input['operator']) ? (string) $input['operator'] : null,
            threshold: isset($input['threshold']) ? (float) $input['threshold'] : null,
            enabled: isset($input['enabled']) ? (bool) $input['enabled'] : null,
        );
    }

    /** @return array<string, mixed> */
    public function toArray(): array {
        $data = [];
        if ($this->name !== null) {
            $data['name'] = $this->name;
        }
        if ($this->metric !== null) {
            $data['metric'] = $this->metric;
        }
        if ($this->operator !== null) {
            $data['operator'] = $this->operator;
        }
        if ($this->threshold !== null) {
            $data['threshold'] = $this->threshold;
        }
        if ($this->enabled !== null) {
            $data['enabled'] = $this->enabled;
        }
        return $data;
    }
}
