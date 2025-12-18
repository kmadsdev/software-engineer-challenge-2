<?php
declare(strict_types=1);
namespace App\Incident\Controller;

use App\Incident\DTO\CreateIncidentDTO;
use App\Incident\Service\IncidentService;
use Hyperf\Di\Annotation\Inject;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\RequestMapping;

#[Controller(prefix: "incidents")]
class IncidentController {
    #[Inject]
    private IncidentService $service;

    #[RequestMapping(path: "", methods: "POST")]
    public function create(CreateIncidentDTO $dto) {
        return $this->service->register($dto->toArray());
    }
}
