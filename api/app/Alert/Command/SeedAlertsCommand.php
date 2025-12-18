<?php

declare(strict_types=1);

namespace App\Alert\Command;

use App\Alert\Service\AlertSeedService;
use Hyperf\Command\Annotation\Command;
use Hyperf\Command\Command as HyperfCommand;
use Hyperf\Di\Annotation\Inject;

#[Command]
class SeedAlertsCommand extends HyperfCommand
{
    #[Inject]
    private AlertSeedService $service;

    protected ?string $name = 'seed:alerts';

    public function handle(): void
    {
        $this->service->seedFromCsv(BASE_PATH . '/alerts-list.csv');
        $this->info('Alerts seeded successfully.');
    }
}
