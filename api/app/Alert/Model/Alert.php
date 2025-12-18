<?php
declare(strict_types=1);
namespace App\Alert\Model;
use Hyperf\DbConnection\Model\Model;

class Alert extends Model {
    protected ?string $table = 'alerts';

    protected array $fillable = [
        'name',
        'metric',
        'operator',
        'threshold',
        'enabled',
    ];
}
