<?php
declare(strict_types=1);
namespace App\Metrics\Controller;

use App\Metrics\Service\MetricsService;
use Hyperf\Di\Annotation\Inject;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\GetMapping;
use Hyperf\HttpServer\Annotation\PostMapping;
use Hyperf\HttpServer\Contract\RequestInterface;
use Psr\Http\Message\ResponseInterface;

#[Controller(prefix: 'metrics')]
class MetricsController{
    #[Inject]
    private MetricsService $service;

    #[Inject]
    private RequestInterface $request;

    #[GetMapping(path: '')]
    public function index(): ResponseInterface {
        $content = $this->service->export();
        return \Hyperf\Context\ApplicationContext::getContainer()
            ->get(\Hyperf\HttpServer\Contract\ResponseInterface::class)
            ->raw($content)
            ->withHeader('Content-Type', 'text/plain; charset=utf-8');
    }

    #[PostMapping(path: 'ingest')]
    public function ingest(): array {
        $payload = $this->request->all();
        return $this->service->ingest($payload);
    }
}
