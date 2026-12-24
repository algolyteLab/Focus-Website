const header = document.querySelector('.focus-header-row');
const menuButton = header.querySelector('.focus-toggle');
const groups = [...header.querySelectorAll('.focus-group')];
header.dataset.interactive = '';

const serviceMain = document.querySelector('main');
if (serviceMain && location.pathname.startsWith('/services/')) {
  const replaceExact = (selector, before, after) => {
    serviceMain.querySelectorAll(selector).forEach((node) => {
      if (node.textContent.trim() === before) node.textContent = after;
    });
  };
  serviceMain.querySelectorAll('[data-slot="card-title"]').forEach((title) => {
    const label = title.textContent.trim();
    if (/^Customs (?:Release|clearance)$/i.test(label)
      || (location.pathname === '/services/container-handling'
        && /^(Import & Transit Container Management|Container Storage|Customs Release|Customs clearance|Controlled Container Release|Container Collection Checks)$/i.test(label))) {
      const card = title.closest('[data-slot="card"]');
      (card?.parentElement?.classList.contains('reveal') ? card.parentElement : card)?.remove();
    }
  });
  replaceExact('dt, h3, p, span', 'On-site Agencies', 'Government Agencies');
  replaceExact('dt, h3, p, span', 'On-site agencies', 'Government Agencies');
  serviceMain.querySelectorAll('h3').forEach((heading) => {
    const card = heading.closest('[data-slot="card"]');
    const description = card?.querySelector('[data-slot="card-description"]');
    const label = heading.textContent.trim().toLowerCase();
    if (!description) return;
    if (label === 'strategic location') {
      heading.textContent = 'Strategic Location';
      description.textContent = 'Strategically located less than 800 metres from Mombasa Port Gate 18, our terminal provides easy port access and facilitates seamless cargo movement.';
    } else if (label === 'government agencies') {
      description.textContent = 'Customs and other relevant government agencies carry out the required cargo verification and inspection.';
    } else if (label === 'secure operations') {
      heading.textContent = 'Secure Operations';
      description.textContent = 'Controlled site access, CCTV monitoring and supervised terminal operations support secure cargo handling and storage.';
    }
  });
  serviceMain.querySelectorAll('p, div, span, dd').forEach((node) => {
    if (node.children.length) return;
    const value = node.textContent
      .replace(/dedicated vehicle terminal/gi, 'designated vehicle terminal')
      .replace(/dedicated Focus CFS terminal/gi, 'designated Focus CFS terminal')
      .replace(/KRA\s*\|\s*KEBS\s*\|\s*KPS(?!\s*\|\s*KEPHIS)/gi, 'KRA | KEBS | KPS | KEPHIS');
    if (location.pathname === '/services/motor-vehicle-transfer'
      && /^Our designated vehicle terminal supports vehicle transfer, recorded (?:receipt|entry), separate storage and authorised release\.$/i.test(value)) {
      node.textContent = 'Our dedicated vehicle terminal ensures secure, efficient transfers and enhanced documentation.';
    } else {
      node.textContent = value;
    }
  });
  const capabilityGrid = serviceMain.querySelector('#capabilities .mt-12.grid');
  if (capabilityGrid) {
    capabilityGrid.classList.remove('lg:grid-cols-3', 'lg:grid-cols-4');
    capabilityGrid.classList.add('lg:grid-cols-2');
  }
  const editorialPlans = {
    'reefer-handling': {
      serviceTitle: 'Reefer Container Handling',
      overviewHeading: 'Reefer container handling for temperature-sensitive cargo',
      capHeading: 'Reefer Handling Capabilities',
      processHeading: 'Reefer Handling Process',
      processSummary: 'Reefer containers are transferred, documented and positioned in designated areas, with electrical connections arranged where required.',
      capabilities: [
        ['Port & Terminal Operations', 'We coordinate efficient reefer container transfers from the Port of Mombasa to our facility.'],
        ['Designated Reefer Storage', 'Containers are positioned in designated reefer areas with access to 36 plug-in points.'],
        ['Documentation & Verification', 'Shipment and container details are recorded and verified to support accurate cargo identification and handling.'],
        ['Reefer Connection Arrangements', 'Electrical connections are arranged for reefer containers requiring power supply.'],
      ],
      steps: [
        ['Pre-arrival Documentation', 'Shipment details, arrival information and handling requirements are agreed with appointed agents ahead of arrival.'],
        ['Transfer to Focus CFS', 'Reefer containers are transferred from the Port of Mombasa to our facility.'],
        ['Container Entry & Reefer Positioning', 'Each container is received, documented and allocated a designated reefer position. Electrical connections are arranged where applicable.'],
        ['Documentation & Verification', 'Container details and applicable documentation are verified in line with operational and regulatory requirements.'],
      ],
      operationsTitle: 'Reefer Handling Infrastructure',
      operationsIntro: 'Our reefer handling infrastructure supports designated container positioning and electrical connection arrangements.',
      equipment: ['Designated reefer handling area.', '36 reefer container plug-in points.', 'Controlled container access and positioning.', 'Shipment documentation and verification procedures.'],
      security: ['CCTV monitoring across the yard.', 'Manned access control for reefer handling areas.', 'Controlled terminal access.', 'Supervised reefer container handling and storage.'],
    },
    'project-cargo': {
      serviceTitle: 'Project Cargo Handling',
      overviewHeading: 'Handling and staging for heavy and complex cargo',
      capHeading: 'Project Cargo Handling Capabilities',
      processHeading: 'Project Cargo Handling Process',
      processSummary: 'Project cargo is assessed, transferred, received and positioned according to its handling and staging requirements.',
      capabilities: [
        ['Port & Terminal Operations', 'We coordinate cargo transfers and staging arrangements for heavy and complex consignments.'],
        ['Consignment Assessment & Planning', 'Cargo dimensions, weight and lifting points are assessed to determine suitable handling requirements.'],
        ['Designated Cargo Staging', 'Project cargo is positioned in designated yard areas according to consignment-specific requirements.'],
        ['Documentation & Verification', 'Cargo details and relevant documentation are managed and verified with appointed agents.'],
      ],
      steps: [
        ['Pre-arrival Cargo Assessment', 'Cargo dimensions, weight, lifting points and expected arrival details are reviewed before transfer.'],
        ['Handling & Staging Plan', 'Equipment, access and designated staging requirements are assessed for each consignment.'],
        ['Cargo Transfer & Yard Placement', 'Cargo is transferred to Focus CFS, received and positioned in a designated staging area.'],
        ['Documentation & Verification', 'Cargo details and applicable documentation are checked in line with operational and regulatory requirements.'],
      ],
      operationsTitle: 'Infrastructure for Project Cargo Operations',
      operationsIntro: 'Our operational infrastructure supports the handling, positioning and staging of heavy and complex consignments.',
      equipment: ['Designated cargo staging areas.', 'Handling equipment suited to heavy and specialist loads.', 'Planned cargo access and transfer arrangements.', 'Controlled facility access and supervised operations.'],
      security: ['Perimeter wall and electric fencing.', 'CCTV monitoring of cargo movements within the facility.', 'Manned security gates.', 'Supervised cargo handling and storage operations.'],
    },
    'out-of-gauge-cargo': {
      serviceTitle: 'Out-of-Gauge (OOG) Cargo Handling',
      overviewHeading: 'Handling and staging for out-of-gauge cargo',
      capHeading: 'Out-of-Gauge Cargo Handling Capabilities',
      processHeading: 'Out-of-Gauge Cargo Handling Process',
      processSummary: 'Out-of-gauge cargo is assessed, transferred, received and positioned according to its dimensions and handling requirements.',
      capabilities: [
        ['Port & Terminal Operations', 'We coordinate the transfer of out-of-gauge cargo from the Port of Mombasa to our facility.'],
        ['Cargo Measurement & Assessment', 'Cargo dimensions, weight and lifting details are reviewed to determine suitable handling requirements.'],
        ['Designated Open-yard Staging', 'Out-of-gauge cargo is positioned in designated open-yard areas according to its dimensions and handling requirements.'],
        ['Documentation & Verification', 'Cargo details and applicable documentation are managed and verified with appointed agents.'],
      ],
      steps: [
        ['Cargo Measurement & Assessment', 'Cargo dimensions, weight and lifting details are reviewed before handling arrangements are confirmed.'],
        ['Load-specific Handling Plan', 'Staging space, handling equipment and access requirements are assessed for each load.'],
        ['Port Transfer & Cargo Placement', 'Cargo is transferred from the Port of Mombasa, received and positioned in a suitable staging area.'],
        ['Documentation & Verification', 'Cargo details and applicable documentation are checked in line with operational and regulatory requirements.'],
      ],
      operationsTitle: 'Infrastructure for Out-of-Gauge Cargo',
      operationsIntro: 'Our infrastructure supports the handling, positioning and staging of cargo beyond standard container dimensions.',
      equipment: ['Designated open-yard staging areas.', 'Space suited to varying cargo dimensions.', 'Handling equipment appropriate to cargo requirements.', 'Controlled facility access and supervised operations.'],
      security: ['CCTV monitoring of yard movements.', 'Manned security gates.', 'Controlled facility access.', 'Supervised cargo handling and storage.'],
    },
    warehousing: {
      serviceTitle: 'Warehousing',
      overviewHeading: 'Covered storage for palletised and loose cargo',
      capHeading: 'Warehousing Capabilities',
      processHeading: 'Warehousing Process',
      processSummary: 'Cargo is received, documented, positioned and managed through organised warehouse operations.',
      capabilities: [
        ['Cargo Receipt & Terminal Operations', 'We receive, inspect and record accepted cargo entering our warehouse facility.'],
        ['Designated Cargo Storage', 'Palletised and loose cargo are positioned in designated covered storage areas according to their requirements.'],
        ['Documentation & Inventory Control', 'Cargo records support accurate identification, stock tracking and storage management.'],
        ['Cargo Handling & Preparation', 'Stored goods are organised and prepared for authorised collection or onward movement.'],
      ],
      steps: [
        ['Cargo Receipt & Inspection', 'Cargo is received, inspected and recorded upon arrival at the facility.'],
        ['Designated Storage', 'Goods are positioned in designated warehouse areas according to their storage requirements.'],
        ['Inventory Records', 'Cargo details and storage records are maintained to support identification and inventory tracking.'],
        ['Cargo Preparation & Dispatch Planning', 'Cargo is prepared according to authorised collection or onward movement instructions.'],
      ],
      operationsTitle: 'Warehousing Infrastructure',
      operationsIntro: 'Our warehouse infrastructure supports covered cargo storage, organised positioning and inventory management.',
      equipment: ['Covered storage for accepted palletised and loose cargo.', 'Designated warehouse storage areas.', 'Cargo receipt and dispatch recording procedures.', 'Controlled site access and supervised operations.'],
      security: ['Warehouse located within the walled and electric-fenced perimeter.', 'Manned access control at facility gates.', 'CCTV monitoring within the facility.', 'Supervised cargo handling and storage operations.'],
    },
    'loose-cargo': {
      serviceTitle: 'Loose Cargo (LCL) Handling',
      overviewHeading: 'Less-than-container-load cargo handling',
      capHeading: 'LCL Cargo Handling Capabilities',
      processHeading: 'LCL Handling Process',
      processSummary: 'LCL cargo is received, unloaded, sorted and positioned in designated storage areas.',
      capabilities: [
        ['Container Handling & Unloading', 'Shared containers are received and unloaded to facilitate individual consignment identification.'],
        ['Consignment Sorting & Storage', 'Cargo is sorted by recipient or reference and positioned in designated storage areas.'],
        ['Documentation & Verification', 'Shipment details and cargo records are maintained to support accurate consignment identification and verification.'],
        ['Cargo Handling & Preparation', 'Individual consignments are organised and prepared for authorised collection or onward movement.'],
      ],
      steps: [
        ['Shared Container Receipt', 'Shared containers are received and recorded at the facility.'],
        ['Container Unloading', 'Containers are unloaded and individual consignments identified.'],
        ['Consignment Sorting & Storage', 'Each consignment is documented, sorted by recipient or reference and positioned in the designated LCL storage area.'],
        ['Documentation & Verification', 'Shipment details and applicable documentation are checked in line with operational and regulatory requirements.'],
      ],
      operationsTitle: 'Infrastructure for Loose Cargo Operations',
      operationsIntro: 'Our infrastructure supports shared-container unloading, consignment sorting and organised cargo storage.',
      equipment: ['Designated LCL and warehouse storage areas.', 'Consignment identification and documentation procedures.', 'Segregated cargo handling where required.', 'Controlled cargo handling and storage areas.'],
      security: ['Cargo handling within the controlled facility perimeter.', 'CCTV monitoring of cargo handling and storage areas.', 'Manned security gates.', 'Supervised cargo sorting and storage operations.'],
    },
    'export-cargo': {
      serviceTitle: 'Export Cargo Handling',
      overviewHeading: 'Export cargo preparation and handling',
      capHeading: 'Export Cargo Handling Capabilities',
      processHeading: 'Export Cargo Handling Process',
      processSummary: 'Export cargo is received, documented, staged and prepared for transfer to the Port of Mombasa.',
      capabilities: [
        ['Port & Terminal Operations', 'We coordinate export cargo preparation and transfer arrangements for onward movement to the Port of Mombasa.'],
        ['Cargo Receipt & Verification', 'Export consignments are received, inspected and recorded at the facility.'],
        ['Cargo Staging & Consolidation', 'Cargo is staged or consolidated according to shipment requirements and the export plan.'],
        ['Documentation & Verification', 'Export shipment details and applicable documentation are managed with appointed clearing and shipping agents.'],
      ],
      steps: [
        ['Pre-arrival Documentation', 'Shipment details and required documentation are coordinated with appointed agents before cargo arrives.'],
        ['Export Cargo Receipt', 'Each consignment is received, inspected and recorded at the facility.'],
        ['Staging & Consolidation', 'Cargo is positioned, staged or consolidated according to the shipment plan.'],
        ['Documentation & Transfer Checks', 'Applicable documents and transfer requirements are verified before cargo is prepared for onward movement.'],
      ],
      operationsTitle: 'Export Operations Infrastructure',
      operationsIntro: 'Our infrastructure supports export cargo receipt, staging, consolidation and preparation for port transfer.',
      equipment: ['Controlled cargo receipt and dispatch procedures.', 'Covered storage and designated staging areas.', 'Cargo documentation and operational management.', 'Designated areas for cargo preparation and consolidation.'],
      security: ['Export cargo handled within the walled and electric-fenced perimeter.', 'CCTV monitoring of cargo staging and handling areas.', 'Manned gate access control.', 'Supervised cargo receipt, handling and dispatch operations.'],
    },
  };
  const plan = editorialPlans[location.pathname.split('/').filter(Boolean).at(-1)];
  if (plan) {
    const pageHeading = serviceMain.querySelector('h1');
    if (pageHeading) pageHeading.textContent = plan.serviceTitle;
    const overviewHeading = serviceMain.querySelector('#overview h2');
    if (overviewHeading) overviewHeading.textContent = plan.overviewHeading;
    const capabilities = serviceMain.querySelector('#capabilities');
    const capabilityHeading = capabilities?.querySelector('h2');
    if (capabilityHeading) capabilityHeading.textContent = plan.capHeading;
    const capabilityCards = [...(capabilities?.querySelectorAll('[data-slot="card"]') || [])];
    capabilityCards.forEach((card, index) => {
      const item = plan.capabilities[index];
      if (!item) {
        (card.parentElement?.classList.contains('reveal') ? card.parentElement : card).remove();
        return;
      }
      const title = card.querySelector('[data-slot="card-title"]');
      const description = card.querySelector('[data-slot="card-description"]');
      if (title) title.textContent = item[0];
      if (description) description.textContent = item[1];
    });

    const process = serviceMain.querySelector('#process');
    const processHeading = process?.querySelector('h2');
    if (processHeading) processHeading.textContent = plan.processHeading;
    const summary = process?.querySelector('.text-lead');
    if (summary) summary.textContent = plan.processSummary;
    const processSteps = [...(process?.querySelectorAll('article.group\\/step') || [])];
    processSteps.forEach((step, index) => {
      const item = plan.steps[index];
      if (!item) {
        step.remove();
        return;
      }
      const title = step.querySelector('h3');
      const description = step.querySelector('p');
      if (title) title.textContent = item[0];
      if (description) description.textContent = item[1];
    });

    const operations = serviceMain.querySelector('#operations');
    if (operations) {
      const eyebrow = operations.querySelector('.eyebrow');
      const heading = operations.querySelector('h2');
      if (eyebrow) eyebrow.textContent = 'Infrastructure & Security';
      if (heading) {
        heading.textContent = plan.operationsTitle;
        let intro = operations.querySelector('[data-editorial-infrastructure-intro]');
        if (!intro) {
          intro = document.createElement('p');
          intro.dataset.editorialInfrastructureIntro = '';
          intro.className = 'mt-5 max-w-3xl text-[0.9375rem] leading-relaxed text-steel-300';
          heading.insertAdjacentElement('afterend', intro);
        }
        intro.textContent = plan.operationsIntro;
      }
      operations.querySelectorAll('h3').forEach((subheading) => {
        const label = subheading.textContent.trim().toLowerCase();
        const list = subheading.parentElement?.querySelector('ul');
        const items = label.includes('infrastructure') ? plan.equipment : label.includes('cargo security') ? plan.security : null;
        if (!list || !items) return;
        [...list.querySelectorAll('li')].forEach((item, index) => {
          if (items[index]) {
            const text = item.querySelector('span:last-child');
            if (text) text.textContent = items[index];
          } else item.remove();
        });
      });
    }
  }
  if (location.pathname === '/services/motor-vehicle-transfer') {
    const capabilityCards = serviceMain.querySelectorAll('#capabilities [data-slot="card"]');
    capabilityCards.forEach((card) => {
      const title = card.querySelector('[data-slot="card-title"]');
      const description = card.querySelector('[data-slot="card-description"]');
      if (!title || !description) return;
      const label = title.textContent.trim();
      if (label === 'Port-to-Terminal Vehicle Transfer') {
        title.textContent = 'Port & Terminal Operations';
        description.textContent = 'We ensure efficient vehicle transfers from the Port of Mombasa to our terminal through enhanced documentation processes.';
      } else if (label === 'Dedicated Vehicle Storage') {
        title.textContent = 'Designated Vehicle Storage';
        description.textContent = 'Vehicles are positioned in designated storage areas within our 3,000-unit capacity terminal.';
      } else if (['Recorded Vehicle Receipt and Release', 'Recorded Vehicle Receipt and Collection', 'Recorded Vehicle Entry and Collection', 'Vehicle Documentation & Verification'].includes(label)) {
        title.textContent = 'Documentation & Verification';
        description.textContent = 'Vehicle details and relevant documentation are recorded and verified to support accurate vehicle identification and tracking.';
      } else if (['Authorised Vehicle Release', 'Vehicle Collection Checks'].includes(label)) {
        title.textContent = 'Vehicle Security';
        description.textContent = 'Controlled access and supervised vehicle movements support secure handling and storage.';
      } else if (['Vehicle Documentation and Release Checks', 'Vehicle Documentation Checks', 'Service for Vehicle Importers and Fleets'].includes(label)) {
        const wrapper = card.parentElement?.classList.contains('reveal') ? card.parentElement : card;
        wrapper.remove();
      }
    });
    const processSummary = serviceMain.querySelector('#process .text-lead');
    if (processSummary) {
      processSummary.textContent = 'Vehicles are transferred to our designated terminal, documented and positioned in allocated storage areas under controlled terminal operations.';
    }
    const processSteps = [...serviceMain.querySelectorAll('#process article.group\\/step')];
    const steps = [
      ['Pre-transfer Documentation', 'Vehicle and shipment details are documented and transfer plans agreed with appointed agents.'],
      ['Transfer to Focus CFS', 'Vehicles are transferred from the Port of Mombasa to our designated terminal.'],
      ['Terminal Entry & Yard Placement', 'Each vehicle is received, documented and assigned a designated storage position.'],
      ['Documentation & Verification', 'Vehicle details and applicable documentation are verified to support accurate records and secure terminal operations.'],
    ];
    processSteps.forEach((step, index) => {
      if (index >= steps.length) {
        step.remove();
        return;
      }
      const heading = step.querySelector('h3');
      const description = step.querySelector('p');
      if (heading) heading.textContent = steps[index][0];
      if (description) description.textContent = steps[index][1];
    });
  }
  if (location.pathname === '/services/container-handling') {
    replaceExact('h3', 'Container Receipt & Recording', 'Port & Terminal Operations');
    replaceExact('h3', 'Pre-arrival Planning', 'Pre-arrival Documentation');
    replaceExact('span, p, li', 'On-site agency support.', 'On site Government Agencies');
    replaceExact('span, p, li', 'On-site agency support', 'On site Government Agencies');
    serviceMain.querySelectorAll('h3').forEach((heading) => {
      const label = heading.textContent.trim();
      if (/^(Container Collection Checks|Authorised Release)$/i.test(label)) {
        const block = heading.closest('[data-slot="card"], .group\\/point, article, li') || heading.parentElement;
        block?.remove();
      }
      const card = heading.closest('[data-slot="card"]');
      const description = card?.querySelector('[data-slot="card-description"]');
      if (!description) return;
      if (/documentation.*verification|verification.*documentation/i.test(label)) {
        description.textContent = 'General cargo is placed at the terminal for verification, then released to the importer by Customs.';
      } else if (/government agencies/i.test(label)) {
        description.textContent = 'Customs and other relevant government agencies carry out the required cargo verification and inspection.';
      } else if (/secure operations/i.test(label)) {
        description.textContent = 'Cargo documentation and gate passes are verified by Customs to ensure compliance and secure cargo handling';
      }
    });
    serviceMain.querySelectorAll('span').forEach((node) => {
      const value = node.textContent.trim();
      if (value === 'Verification of release documentation and gate passes. Supervised cargo handling and release procedures.') {
        node.textContent = 'Verification of cargo documentation and gate passes, alongside supervised cargo handling and efficient terminal operations.';
      }
    });
    serviceMain.querySelectorAll('[data-slot="card-description"]').forEach((description) => {
      if (description.textContent.trim() === 'Strategically positioned road access facilitates the onward movement of cargo to inland destinations.') {
        description.textContent = 'Government agencies, including KEPHIS, support cargo verification and inspection at the terminal.';
      }
    });
    serviceMain.querySelectorAll('[data-slot="card-title"]').forEach((title) => {
      const card = title.closest('[data-slot="card"]');
      const description = card?.querySelector('[data-slot="card-description"]');
      if (!description) return;
      if (title.textContent.trim() === 'Port & Terminal Operations') {
        description.textContent = 'We ensure enhanced documentation processes and efficient transfer of cargo from the port to our terminal.';
      } else if (/designated yard storage/i.test(title.textContent)) {
        description.textContent = 'Containers are positioned in designated storage areas to ensure organised stacking and efficient loading.';
      } else if (/inland|location/i.test(title.textContent)
        || /Port of Mombasa.*road connections to inland/i.test(description.textContent)) {
        description.textContent = 'Strategically located less than 800 metres from Mombasa Port Gate 18, our terminal provides easy port access and facilitates seamless cargo movement.';
      } else if (/security|secure operations/i.test(title.textContent)) {
        description.textContent = 'Cargo documentation and gate passes are verified by Customs to ensure compliance and secure cargo handling';
      } else if (/yard/i.test(title.textContent)) {
        description.textContent = 'Dedicated yard operations support efficient loading and organised stacking.';
      }
    });
    serviceMain.querySelectorAll('#process h3').forEach((heading) => {
      if (/^Authorised Release$/i.test(heading.textContent.trim())) {
        (heading.closest('[data-slot="card"], .group\\/point, article, li') || heading.parentElement)?.remove();
      } else if (/^Verification & Clearance$/i.test(heading.textContent.trim())) {
        const block = heading.closest('[data-slot="card"], .group\\/point, article, li') || heading.parentElement;
        const description = block?.querySelector('p, [data-slot="card-description"]');
        if (description) description.textContent = 'Cargo is presented for verification, with documentation support ahead of subsequent release by Customs.';
      }
    });
    serviceMain.querySelectorAll('p').forEach((node) => {
      const value = node.textContent.trim();
      if (value.startsWith('From container receipt')) node.remove();
      else if (value === 'Pre-arrival Planning') node.textContent = 'Pre-arrival Documentation';
      else if (value === 'Containers are positioned in designated storage areas to ensure organised stacking and efficient retrieval.') {
        node.textContent = 'Containers are positioned in designated storage areas to ensure organised stacking and efficient loading.';
      }
      else if (value.startsWith('Containers are placed at the terminal')) {
        node.textContent = 'Containers are placed at the terminal for Customs verification and released to the importer by Customs after clearance by the relevant government agencies.';
      }
      else if (value.includes('Kipevu') && /transfer/i.test(value)) {
        node.textContent = value
          .replace(/our\s+Kipevu\s+facility/gi, 'our facility')
          .replace(/Kipevu/gi, 'our facility')
          .replace(/(?:our\s+){2,}facility(?:\s+facility)+/gi, 'our facility');
      } else if (/^Containers are transferred from the Port of Mombasa/i.test(value)) {
        node.textContent = value.replace(/(?:our\s+){2,}facility(?:\s+facility)+/gi, 'our facility');
      } else if (value.includes('Required documentation and applicable cargo checks are managed before release')) {
        node.textContent = 'General cargo is placed at the terminal for verification, then released to the importer by Customs.';
      } else if (value.includes('Supervised cargo handling and release procedures')) {
        node.textContent = value.replace('Verification of release documentation and gate passes. Supervised cargo handling and release procedures', 'Verification of cargo documentation and gate passes, alongside supervised cargo handling and efficient terminal operations.');
      } else if (value.includes('To facilitate container collection, manage with your clearing agent or our operations team')) {
        node.textContent = value.replace('To facilitate container collection, manage with your clearing agent or our operations team', 'To facilitate container collection, liaise with your clearing agent or our operations team');
      } else if (value.includes('Manage with your clearing agent or our operations team')) {
        node.textContent = value.replace('Manage with your clearing agent or our operations team', 'Liaise with your clearing agent or our operations team');
      }
    });
    serviceMain.querySelectorAll('p').forEach((node) => {
      if (/to facilitate container collection, manage with your clearing agent or our operations team to confirm the applicable documentation requirements\./i.test(node.textContent.trim())) {
        node.textContent = 'To facilitate container collection, liaise with your clearing agent or our operations team to confirm the applicable documentation requirements.';
      }
    });
    const processSummary = serviceMain.querySelector('#process .text-lead');
    if (processSummary) {
      processSummary.textContent = 'The Focus CFS team receives, records and positions containers, while assisting with documentation for verification and subsequent container release by Customs.';
    }
  }

  serviceMain.querySelectorAll('p, div, span, dd, dt, h1, h2, h3, h4, li').forEach((node) => {
    if (node.children.length) return;
    const dutyReceiptMarker = '__PRESERVE_DUTY_RECEIPT__';
    const value = node.textContent
      .replace(/Duty Receipt/gi, dutyReceiptMarker)
      .replace(/\breceipt\b/gi, (word) => /^[A-Z]/.test(word) ? 'Entry' : 'entry')
      .replace(/\bcoordinating\b/gi, (word) => /^[A-Z]/.test(word) ? 'Arranging' : 'arranging')
      .replace(/\bcoordinated\b/gi, (word) => /^[A-Z]/.test(word) ? 'Arranged' : 'arranged')
      .replace(/\bcoordination\b/gi, (word) => /^[A-Z]/.test(word) ? 'Planning' : 'planning')
      .replace(/\bcoordinates\b/gi, (word) => /^[A-Z]/.test(word) ? 'Arranges' : 'arranges')
      .replace(/\bcoordinate\b/gi, (word) => /^[A-Z]/.test(word) ? 'Arrange' : 'arrange')
      .replaceAll(dutyReceiptMarker, 'Duty payment confirmation');
    if (node.textContent !== value) node.textContent = value;
  });
}

const sectionNav = document.querySelector('main nav[aria-label="On this page"]');
if (sectionNav) {
  const siteHeader = header.closest('.focus-header');
  const syncSectionOffsets = () => {
    if (!siteHeader) return;
    const headerHeight = Math.ceil(siteHeader.getBoundingClientRect().height);
    document.documentElement.style.setProperty('--focus-section-nav-top', `${headerHeight}px`);
    document.documentElement.style.setProperty(
      '--focus-section-scroll-margin',
      `${headerHeight + Math.ceil(sectionNav.getBoundingClientRect().height) + 12}px`,
    );
  };
  syncSectionOffsets();
  window.addEventListener('resize', syncSectionOffsets, { passive: true });
  window.addEventListener('load', syncSectionOffsets);
  if (siteHeader && 'ResizeObserver' in window) {
    new ResizeObserver(syncSectionOffsets).observe(siteHeader);
  }

  const links = [...sectionNav.querySelectorAll('a[href*="#"]')];
  const entries = links.map((link) => ({
    link,
    section: document.getElementById(decodeURIComponent(link.hash.slice(1))),
  })).filter((entry) => entry.section);
  const list = sectionNav.querySelector('ul');
  let activeId = null;

  const centerLink = (link, smooth) => {
    if (!list || list.scrollWidth <= list.clientWidth + 2) return;
    const linkRect = link.getBoundingClientRect();
    const listRect = list.getBoundingClientRect();
    const left = linkRect.left - listRect.left + list.scrollLeft - (list.clientWidth - linkRect.width) / 2;
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    list.scrollTo({ left: Math.max(0, left), behavior: smooth && !reduceMotion ? 'smooth' : 'auto' });
  };

  const activate = (id, smooth = true) => {
    if (!id || activeId === id) return;
    activeId = id;
    links.forEach((link) => {
      const current = link.hash.slice(1) === id;
      link.classList.toggle('is-current-section', current);
      if (current) {
        link.setAttribute('aria-current', 'location');
        centerLink(link, smooth);
      } else {
        link.removeAttribute('aria-current');
      }
    });
  };

  const updateSection = (smooth = true) => {
    if (!entries.length) return;
    const threshold = sectionNav.getBoundingClientRect().bottom + Math.min(160, window.innerHeight * .25);
    let current = entries[0];
    for (const entry of entries) {
      if (entry.section.getBoundingClientRect().top <= threshold) current = entry;
    }
    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4) {
      current = entries[entries.length - 1];
    }
    activate(current.section.id, smooth);
  };

  links.forEach((link) => link.addEventListener('click', () => {
    activate(decodeURIComponent(link.hash.slice(1)), false);
  }));
  window.addEventListener('scroll', () => updateSection(true), { passive: true });
  window.addEventListener('resize', () => updateSection(false), { passive: true });
  window.addEventListener('hashchange', () => updateSection(true));
  window.addEventListener('load', () => updateSection(false));
  updateSection(false);
}

if (document.querySelector('.focus-hero')) {
  const homepageHeader = header.closest('.focus-header');
  const updateHeader = () => homepageHeader.toggleAttribute('data-scrolled', window.scrollY > 16);
  updateHeader();
  window.addEventListener('scroll', updateHeader, { passive: true });
  window.addEventListener('pageshow', updateHeader);
}

function closeGroups(except) {
  for (const group of groups) {
    if (group !== except && group.open) group.open = false;
  }
}

menuButton.addEventListener('click', () => {
  const wasOpen = menuButton.getAttribute('aria-expanded') === 'true';
  menuButton.setAttribute('aria-expanded', String(!wasOpen));
  if (wasOpen) closeGroups();
});

for (const group of groups) {
  group.addEventListener('toggle', () => {
    if (group.open) closeGroups(group);
  });
}

document.addEventListener('click', (event) => {
  if (!header.contains(event.target)) {
    closeGroups();
    menuButton.setAttribute('aria-expanded', 'false');
  }
});

header.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  const activeGroup = event.target.closest('.focus-group[open]');
  if (activeGroup) {
    activeGroup.open = false;
    activeGroup.querySelector('summary').focus();
  } else if (menuButton.getAttribute('aria-expanded') === 'true') {
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.focus();
  }
});

const customImages = document.querySelectorAll(
  '.focus-brand img, .focus-hero-media img, .focus-page-media img, .focus-service-media img, .focus-capabilities-photo img, .focus-award-photo img, .focus-contact-map img',
);
for (const image of customImages) {
  image.addEventListener('error', () => { image.hidden = true; }, { once: true });
  if (image.complete && image.naturalWidth === 0) image.hidden = true;
}

const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
const logos = document.querySelector('.focus-organizations');
if (logos) {
  const updateLogoMotion = () => {
    if (motionPreference.matches) {
      delete logos.dataset.logoMotion;
    } else {
      logos.dataset.logoMotion = 'playing';
    }
  };
  motionPreference.addEventListener('change', updateLogoMotion);
  updateLogoMotion();
}

for (const carousel of document.querySelectorAll('[data-services-carousel]')) {
  const track = carousel.querySelector('[data-services-track]');
  const cards = [...track.children];
  const previous = carousel.querySelector('[data-carousel-prev]');
  const next = carousel.querySelector('[data-carousel-next]');
  const dots = [...carousel.querySelectorAll('[data-carousel-dot]')];
  let activeIndex = 0;
  let swipeStartX = null;
  let swipeStartY = null;
  let swipePointerId = null;
  let suppressClick = false;

  const render = () => {
    const style = window.getComputedStyle(track);
    const gap = parseFloat(style.columnGap) || 0;
    const cardWidth = cards[0]?.getBoundingClientRect().width || 0;
    const step = cardWidth + gap;
    const visibleCount = window.matchMedia('(max-width: 42rem)').matches ? 1
      : window.matchMedia('(max-width: 65rem)').matches ? 2 : 3;
    const lastStart = Math.max(0, cards.length - visibleCount);
    activeIndex = Math.min(activeIndex, lastStart);
    track.style.transform = `translateX(${-activeIndex * step}px)`;
    previous.disabled = activeIndex === 0;
    next.disabled = activeIndex >= lastStart;
    dots.forEach((dot, index) => {
      dot.hidden = index > lastStart;
      if (index === activeIndex) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
  };

  previous.addEventListener('click', () => {
    activeIndex = Math.max(0, activeIndex - 1);
    render();
  });
  next.addEventListener('click', () => {
    activeIndex += 1;
    render();
  });
  dots.forEach((dot, index) => dot.addEventListener('click', () => {
    activeIndex = index;
    render();
  }));
  carousel.addEventListener('pointerdown', (event) => {
    if (!['touch', 'pen'].includes(event.pointerType)) return;
    swipeStartX = event.clientX;
    swipeStartY = event.clientY;
    swipePointerId = event.pointerId;
    suppressClick = false;
    carousel.setPointerCapture(event.pointerId);
  });
  carousel.addEventListener('pointerup', (event) => {
    if (event.pointerId !== swipePointerId || swipeStartX === null) return;
    const deltaX = event.clientX - swipeStartX;
    const deltaY = event.clientY - swipeStartY;
    const threshold = Math.max(40, (cards[0]?.getBoundingClientRect().width || 0) * .15);
    if (Math.abs(deltaX) > threshold && Math.abs(deltaX) > Math.abs(deltaY)) {
      activeIndex += deltaX < 0 ? 1 : -1;
      activeIndex = Math.max(0, Math.min(activeIndex, cards.length - 1));
      suppressClick = true;
      render();
    }
    swipeStartX = null;
    swipeStartY = null;
    swipePointerId = null;
  });
  carousel.addEventListener('pointercancel', () => {
    swipeStartX = null;
    swipeStartY = null;
    swipePointerId = null;
  });
  carousel.addEventListener('click', (event) => {
    if (!suppressClick) return;
    event.preventDefault();
    event.stopPropagation();
    suppressClick = false;
  }, true);
  window.addEventListener('resize', render);
  render();
}

const sectionNavigation = document.querySelector('.focus-section-nav');
if (sectionNavigation) {
  const sections = [...document.querySelectorAll('[data-scroll-section]')];
  const control = sectionNavigation.querySelector('[data-scroll-control]');

  if (sections.length > 1) {
    let animationFrame = 0;
    let settleFrame = 0;
    let pendingIndex = null;
    let direction = 'down';

    const sectionTitle = (section) => (
      section.dataset.scrollLabel
      || section.querySelector('h1, h2')?.innerText.replace(/\s+/g, ' ').trim()
      || 'section'
    );

    const setControlDirection = (index) => {
      direction = index === sections.length - 1 ? 'up' : 'down';
      const targetIndex = index + (direction === 'down' ? 1 : -1);
      const action = direction === 'down' ? 'Next' : 'Previous';
      const label = `${action} section: ${sectionTitle(sections[targetIndex])}`;
      control.dataset.direction = direction;
      control.setAttribute('aria-label', label);
      control.title = label;
    };

    const currentIndex = () => {
      const threshold = Math.min(window.innerHeight * .4, window.innerHeight - 80);
      let index = 0;
      for (let candidate = 1; candidate < sections.length; candidate += 1) {
        const targetThreshold = sections[candidate].matches('.focus-footer') ? 96 : threshold;
        if (sections[candidate].getBoundingClientRect().top > targetThreshold) break;
        index = candidate;
      }
      if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2) {
        return sections.length - 1;
      }
      return index;
    };

    const updateControls = () => {
      animationFrame = 0;
      setControlDirection(currentIndex());
      sectionNavigation.hidden = false;
    };

    const scheduleUpdate = () => {
      if (!animationFrame) animationFrame = window.requestAnimationFrame(updateControls);
    };

    const move = () => {
      const index = pendingIndex === null ? currentIndex() : pendingIndex;
      direction = index === sections.length - 1 ? 'up' : 'down';
      const offset = direction === 'down' ? 1 : -1;
      const targetIndex = Math.max(0, Math.min(sections.length - 1, index + offset));
      pendingIndex = targetIndex;
      const target = sections[targetIndex];
      const targetMargin = parseFloat(window.getComputedStyle(target).scrollMarginTop) || 0;
      target.scrollIntoView({
        behavior: motionPreference.matches ? 'auto' : 'smooth',
        block: 'start',
      });
      scheduleUpdate();

      if (settleFrame) window.cancelAnimationFrame(settleFrame);
      const startedAt = performance.now();
      const releasePendingTarget = () => {
        const atDocumentBottom = window.scrollY + window.innerHeight
          >= document.documentElement.scrollHeight - 2;
        const targetAligned = Math.abs(target.getBoundingClientRect().top - targetMargin) <= 3;
        const targetReached = targetAligned
          || (targetIndex === sections.length - 1 && atDocumentBottom);
        if (targetReached || performance.now() - startedAt >= 3000) {
          pendingIndex = null;
          settleFrame = 0;
          scheduleUpdate();
          return;
        }
        settleFrame = window.requestAnimationFrame(releasePendingTarget);
      };
      settleFrame = window.requestAnimationFrame(releasePendingTarget);
    };

    control.addEventListener('click', move);
    window.addEventListener('scroll', scheduleUpdate, { passive: true });
    window.addEventListener('scrollend', () => {
      pendingIndex = null;
      scheduleUpdate();
    });
    window.addEventListener('resize', scheduleUpdate);
    window.addEventListener('pageshow', scheduleUpdate);
    window.addEventListener('hashchange', scheduleUpdate);
    updateControls();
  }
}

if (!motionPreference.matches && 'IntersectionObserver' in window && Element.prototype.animate) {
  const runningReveals = new Set();
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      if (motionPreference.matches || entry.target.matches(':focus-within')) continue;

      // Elements already visible on load remain steady while the hero enters.
      if (entry.boundingClientRect.top < window.innerHeight * .75) continue;
      const siblings = entry.target.parentElement.children;
      const staggered = entry.target.matches('.focus-service, .focus-capabilities-list li');
      const cardOffset = staggered ? Array.from(siblings).indexOf(entry.target) : 0;
      const heading = entry.target.matches('.focus-organizations h2, .focus-capabilities-content');
      const animation = entry.target.animate(
        heading
          ? [{ opacity: 0, transform: 'translateX(-28px)' }, { opacity: 1, transform: 'translateX(0)' }]
          : [{ opacity: 0.35, transform: 'translateY(24px)' }, { opacity: 1, transform: 'translateY(0)' }],
        { duration: 680, delay: Math.max(0, cardOffset % 3) * 70, easing: 'cubic-bezier(.22, 1, .36, 1)', fill: 'backwards' },
      );
      const cancelOnFocus = () => animation.cancel();
      runningReveals.add(animation);
      animation.onfinish = animation.oncancel = () => {
        runningReveals.delete(animation);
        entry.target.removeEventListener('focusin', cancelOnFocus);
      };
      entry.target.addEventListener('focusin', cancelOnFocus);
    }
  }, { rootMargin: '0px 0px -32px 0px' });

  for (const section of document.querySelectorAll(
    '.focus-section-heading, .focus-organizations h2, .focus-service, .focus-capabilities-photo, .focus-capabilities-content, .focus-capabilities-list li, .focus-award-photo, .focus-award-copy, .focus-contact-panel > .focus-wrap, .focus-contact-map',
  )) {
    observer.observe(section);
  }

  motionPreference.addEventListener('change', (event) => {
    if (!event.matches) return;
    observer.disconnect();
    for (const animation of runningReveals) animation.cancel();
  });
}

const typewriter = document.querySelector('.focus-capabilities-type-line');
if (typewriter && 'IntersectionObserver' in window) {
  const parts = Array.from(typewriter.querySelectorAll('.focus-typewriter-part'));
  const text = parts.map((part) => part.textContent || '');
  const characterCount = text.reduce((count, part) => count + part.length, 0);
  let timer;
  const observer = new IntersectionObserver((entries) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    observer.disconnect();
    if (motionPreference.matches) return;

    parts.forEach((part) => { part.textContent = ''; });
    typewriter.classList.add('is-typing');
    let index = 0;
    timer = window.setInterval(() => {
      index += 1;
      let remaining = index;
      parts.forEach((part, partIndex) => {
        part.textContent = text[partIndex].slice(0, Math.max(0, Math.min(remaining, text[partIndex].length)));
        remaining -= text[partIndex].length;
      });
      if (index >= characterCount) {
        window.clearInterval(timer);
        typewriter.classList.remove('is-typing');
      }
    }, 45);
  }, { threshold: 0.6 });

  observer.observe(typewriter);
  motionPreference.addEventListener('change', (event) => {
    if (!event.matches) return;
    observer.disconnect();
    window.clearInterval(timer);
    parts.forEach((part, index) => { part.textContent = text[index]; });
    typewriter.classList.remove('is-typing');
  });
}

for (const form of document.querySelectorAll('main form')) {
  if (form.matches('.focus-enquiry-form')) {
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      const fields = new FormData(form);
      const subject = 'Focus CFS enquiry: ' + fields.get('service');
      const body = [
        'Name: ' + fields.get('name'),
        'Email: ' + fields.get('email'),
        'Phone: ' + fields.get('phone'),
        '',
        fields.get('message'),
      ].join('\r\n');
      window.location.href = 'mailto:info@focus.co.ke?subject=' + encodeURIComponent(subject)
        + '&body=' + encodeURIComponent(body);
    });
    form.hidden = false;
    continue;
  }
}
