<?php
declare(strict_types=1);
namespace App\Alert\Controller;
use App\Alert\DTO\CreateAlertDTO;
use App\Alert\Service\AlertService;
use Hyperf\Di\Annotation\Inject;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\RequestMapping;

#[Controller(prefix: "alerts")]
class AlertController {
    #[Inject]
    private AlertService $service;

    #[RequestMapping(path: "", methods: "POST")]
    public function create(CreateAlertDTO $dto) {
        return $this->service->create($dto->toArray());
    }
}
