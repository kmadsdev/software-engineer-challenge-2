<?php
declare(strict_types=1);
namespace App\Incident\Controller;
use App\Incident\Service\IncidentService;
use Hyperf\Di\Annotation\Inject;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\DeleteMapping;
use Hyperf\HttpServer\Annotation\GetMapping;
use Psr\Http\Message\ResponseInterface;

#[Controller(prefix: 'incidents')]
class IncidentController {
    #[Inject]
    private IncidentService $service;

    #[GetMapping(path: '')]
    public function index(): array {
        return $this->service->list();
    }

    #[GetMapping(path: '{id:\d+}')]
    public function show(int $id): array|ResponseInterface {
        $incident = $this->service->find($id);
        if (! $incident) {
            return $this->notFound();
        }
        return $incident;
    }

    #[DeleteMapping(path: '{id:\d+}')]
    public function destroy(int $id): array|ResponseInterface {
        if (! $this->service->delete($id)) {
            return $this->notFound();
        }
        return ['deleted' => true];
    }

    private function notFound(): ResponseInterface {
        return \Hyperf\Context\ApplicationContext::getContainer()
            ->get(\Hyperf\HttpServer\Contract\ResponseInterface::class)
            ->json(['error' => 'Incident not found'], 404);
    }
}
