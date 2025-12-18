<?php
declare(strict_types=1);
namespace App\Metrics\Controller;
use App\Metrics\Service\MetricsService;
use Hyperf\Di\Annotation\Inject;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\RequestMapping;

#[Controller(prefix: "metrics")]
class MetricsController {
    #[Inject]
    private MetricsService $service;

    #[RequestMapping(path: "", methods: "GET")]
    public function index() {
        return $this->service->export();
    }
}
