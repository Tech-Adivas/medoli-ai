import { Module } from '@nestjs/common';
import { ConfigModule } from '@nestjs/config';

import { HealthModule } from './modules/health/health.module';

@Module({
  imports: [
    ConfigModule.forRoot({ isGlobal: true }),
    HealthModule
    // TODO: inventory, orders, seller, ai-orchestration, identity modules
  ],
  controllers: [],
  providers: []
})
export class AppModule {}
