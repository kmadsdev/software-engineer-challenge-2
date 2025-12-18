<?php
declare(strict_types=1);
namespace App\Alert\DTO;
use Hyperf\Validation\Request\FormRequest;

class CreateAlertDTO extends FormRequest {
    public function rules(): array {
        return [
            'name' => 'required|string',
            'metric' => 'required|string',
            'operator' => 'required|in:>,<,>=,<=,==',
            'threshold' => 'required|numeric',
        ];
    }

    public function authorize(): bool {
        return true;
    }

    public function toArray(): array {
        return [
            'name' => $this->input('name'),
            'metric' => $this->input('metric'),
            'operator' => $this->input('operator'),
            'threshold' => (float) $this->input('threshold'),
        ];
    }
}
