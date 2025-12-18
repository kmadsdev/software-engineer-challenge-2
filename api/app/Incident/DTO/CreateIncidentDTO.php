<?php
declare(strict_types=1);
namespace App\Incident\DTO;
use Hyperf\Validation\Request\FormRequest;

class CreateIncidentDTO extends FormRequest {
    public function rules(): array {
        return [
            'metricName' => 'required|string',
            'appName' => 'required|string',
            'value' => 'required|numeric',
        ];
    }

    public function authorize(): bool {
        return true;
    }

    public function toArray(): array {
        return [
            'metric_name' => $this->input('metricName'),
            'app_name' => $this->input('appName'),
            'value' => (float)$this->input('value'),
        ];
    }
}
